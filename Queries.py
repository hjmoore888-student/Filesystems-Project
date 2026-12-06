import mysql.connector
import os

db = None
mycursor = None


def Connect():
    global db, mycursor
    db = mysql.connector.connect(
        host="localhost",
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database="hospital_provider_db"
    )
    mycursor = db.cursor(dictionary=True)


def Close():
    db.rollback()
    mycursor.close()
    db.close()


def Visit_Exists(visit_id):
    mycursor.execute('SELECT VisitID FROM Visit WHERE VisitID = %s', (visit_id,))
    return len(mycursor.fetchall()) > 0


def Diagnosis_Exists(diagnosis_id):
    mycursor.execute('SELECT DiagnosisID FROM Diagnosis WHERE DiagnosisID = %s', (diagnosis_id,))
    return len(mycursor.fetchall()) > 0


def Login(username, password):
    mycursor.execute('SELECT SSN FROM Provider WHERE Username = %s AND BINARY Password = %s', (username, password))
    rows = mycursor.fetchall()
    if len(rows) == 1:
        return 'Provider', rows[0]['SSN']

    mycursor.execute('SELECT SSN FROM Staff WHERE Username = %s AND BINARY Password = %s', (username, password))
    rows = mycursor.fetchall()
    if len(rows) == 1:
        return 'Staff', rows[0]['SSN']
    return None, None


def Search_Patient(value):
    mycursor.execute("""
        SELECT Person.*, Person_Phone.PhoneNumber
        FROM Person
        LEFT JOIN Person_Phone ON Person.SSN = Person_Phone.SSN
        WHERE Person.SSN NOT IN (SELECT SSN FROM Staff)
        AND Person.SSN NOT IN (SELECT SSN FROM Provider)
        AND (Person.SSN = %s OR Person.Name LIKE %s)
        """, (value, '%' + value + '%'))
    return mycursor.fetchall()


def Is_Patient(ssn):
    mycursor.execute("""
        SELECT SSN
        FROM Person
        WHERE SSN = %s
        AND SSN NOT IN (SELECT SSN FROM Staff)
        AND SSN NOT IN (SELECT SSN FROM Provider)
        """, (ssn,))
    return len(mycursor.fetchall()) > 0


def Add_Patient(name, dob, street, city, state, zip_code, ssn, phone):
    mycursor.execute('INSERT INTO Person (Name, DOB, Street, City, State, Zip, SSN) VALUES (%s,%s,%s,%s,%s,%s,%s)', (name, dob, street, city, state, zip_code, ssn))
    if phone:
        mycursor.execute('INSERT INTO Person_Phone VALUES (%s,%s)', (ssn, phone))
    db.commit()


def Add_Visit(visit_id, date, ssn, department, reason):
    mycursor.execute('INSERT INTO Visit VALUES (%s,%s,%s,%s)', (visit_id,date,ssn,department))
    mycursor.execute('INSERT INTO Visit_Reason VALUES (%s,%s)', (visit_id,reason))
    db.commit()


def Add_Diagnosis(visit_id, diagnosis_id, name, description):
    mycursor.execute('INSERT INTO Diagnosis VALUES (%s,%s,%s)', (diagnosis_id,name,description))
    mycursor.execute('INSERT INTO Visit_Diagnosis VALUES (%s,%s)', (visit_id,diagnosis_id))
    db.commit()


def Add_Recommendation(diagnosis_id, recommendation_id, referral):
    mycursor.execute('INSERT INTO Recommendation VALUES (%s,%s)', (diagnosis_id,recommendation_id))
    mycursor.execute('INSERT INTO Recommendation_Referral VALUES (%s,%s,%s)', (diagnosis_id,recommendation_id,referral))
    db.commit()


def Filter_Column(criteria):
    if criteria == '1':
        return 'v.VisitDate'
    elif criteria == '2':
        return 'd.DiagnosisName'
    elif criteria == '3':
        return 'dep.DeptName'
    elif criteria == '4':
        return 'h.HospitalName'
    else:
        raise ValueError('Invalid criteria')


def Search_Filter(criteria, value):
    mycursor.execute("""
        SELECT p.SSN, p.Name, v.VisitID, v.VisitDate, d.DiagnosisID, d.DiagnosisName, dep.DeptName, h.HospitalName
        FROM Person p
        JOIN Visit v ON p.SSN=v.SSN
        LEFT JOIN Visit_Diagnosis vd ON v.VisitID=vd.VisitID
        LEFT JOIN Diagnosis d ON vd.DiagnosisID=d.DiagnosisID
        LEFT JOIN Department dep ON v.DepartmentID=dep.DepartmentID
        LEFT JOIN Department_Hospital dh ON dep.DepartmentID=dh.DepartmentID
        LEFT JOIN Hospital h ON dh.HospitalID=h.HospitalID
        """ + ' WHERE ' + Filter_Column(criteria) + ' = %s', (value,))
    return mycursor.fetchall()


def View_Patient_History(ssn):
    mycursor.execute("""
        SELECT p.SSN,p.Name,v.VisitID,v.VisitDate,vr.ReasonForVisit,d.DiagnosisName,d.Description, r.RecommendationID,rr.Referral,dep.DeptName,h.HospitalName
        FROM Person p
        JOIN Visit v ON p.SSN=v.SSN
        LEFT JOIN Visit_Reason vr ON v.VisitID=vr.VisitID
        LEFT JOIN Visit_Diagnosis vd ON v.VisitID=vd.VisitID
        LEFT JOIN Diagnosis d ON vd.DiagnosisID=d.DiagnosisID
        LEFT JOIN Recommendation r ON d.DiagnosisID=r.DiagnosisID
        LEFT JOIN Recommendation_Referral rr ON r.DiagnosisID=rr.DiagnosisID AND r.RecommendationID=rr.RecommendationID
        LEFT JOIN Department dep ON v.DepartmentID=dep.DepartmentID
        LEFT JOIN Department_Hospital dh ON dep.DepartmentID=dh.DepartmentID
        LEFT JOIN Hospital h ON dh.HospitalID=h.HospitalID
        WHERE v.SSN=%s
        ORDER BY v.VisitDate
        """, (ssn,))
    visits = mycursor.fetchall()
    mycursor.execute('SELECT pr.* FROM Person p JOIN Patient_Records pr ON p.SSN=pr.SSN WHERE p.SSN=%s', (ssn,))
    records = mycursor.fetchall()
    return visits, records


def Add_Patient_Record(record_id, date, notes, ssn):
    if not Is_Patient(ssn):
        raise ValueError('Patient not found')
    mycursor.execute('INSERT INTO Patient_Records VALUES (%s,%s,%s,%s)', (record_id,date,notes,ssn))
    db.commit()


def Update_Patient_Record(staff_id, record_id, date, notes, login_ssn):
    mycursor.execute('SELECT SSN FROM Staff WHERE StaffID=%s AND SSN=%s', (staff_id,login_ssn))
    staff = mycursor.fetchall()
    if not staff:
        raise ValueError('Use your own staff ID')
    mycursor.execute('UPDATE Patient_Records SET RecordDate=%s, Notes=%s WHERE RecordID=%s', (date,notes,record_id))
    mycursor.execute('INSERT INTO StaffUpdatesRecord VALUES (%s,%s) ON DUPLICATE KEY UPDATE RecordID=RecordID', (login_ssn,record_id))
    db.commit()


def Edit_Record(choice, identifier, attribute, value, staff_ssn=None):
    if choice == '1':
        if not Is_Patient(identifier):
            raise ValueError('Patient not found')
        if attribute not in ('Name', 'DOB', 'Street', 'City', 'State', 'Zip'):
            raise ValueError('Invalid attribute')
        mycursor.execute('UPDATE Person SET ' + attribute + ' = %s WHERE SSN = %s', (value, identifier))
    elif choice == '2':
        if attribute not in ('VisitDate', 'DepartmentID'):
            raise ValueError('Invalid attribute')
        mycursor.execute('UPDATE Visit SET ' + attribute + ' = %s WHERE VisitID = %s', (value, identifier))
    elif choice == '3':
        if attribute not in ('DiagnosisName', 'Description'):
            raise ValueError('Invalid attribute')
        mycursor.execute('UPDATE Diagnosis SET ' + attribute + ' = %s WHERE DiagnosisID = %s', (value, identifier))
    elif choice == '4':
        if attribute not in ('RecordDate', 'Notes'):
            raise ValueError('Invalid attribute')
        mycursor.execute('UPDATE Patient_Records SET ' + attribute + ' = %s WHERE RecordID = %s', (value, identifier))
        mycursor.execute('INSERT INTO StaffUpdatesRecord VALUES (%s,%s) ON DUPLICATE KEY UPDATE RecordID=RecordID', (staff_ssn, identifier))
    else:
        raise ValueError('Invalid record type')
    db.commit()


def Delete_Record(choice, identifier):
    if choice == '1':
        if not Is_Patient(identifier):
            raise ValueError('Patient not found')
        mycursor.execute('DELETE FROM StaffUpdatesRecord WHERE RecordID IN (SELECT RecordID FROM Patient_Records WHERE SSN=%s)', (identifier,))
        mycursor.execute('DELETE FROM Visit_Reason WHERE VisitID IN (SELECT VisitID FROM Visit WHERE SSN=%s)', (identifier,))
        mycursor.execute('DELETE FROM Visit_Diagnosis WHERE VisitID IN (SELECT VisitID FROM Visit WHERE SSN=%s)', (identifier,))
        mycursor.execute('DELETE FROM Visit WHERE SSN=%s', (identifier,))
        mycursor.execute('DELETE FROM Patient_Records WHERE SSN=%s', (identifier,))
        mycursor.execute('DELETE FROM Person_Phone WHERE SSN=%s', (identifier,))
        mycursor.execute('DELETE FROM Person WHERE SSN=%s', (identifier,))
    elif choice == '2':
        mycursor.execute('DELETE FROM Visit_Reason WHERE VisitID=%s', (identifier,))
        mycursor.execute('DELETE FROM Visit_Diagnosis WHERE VisitID=%s', (identifier,))
        mycursor.execute('DELETE FROM Visit WHERE VisitID=%s', (identifier,))
    elif choice == '3':
        mycursor.execute('DELETE FROM Recommendation_Referral WHERE DiagnosisID=%s', (identifier,))
        mycursor.execute('DELETE FROM Recommendation WHERE DiagnosisID=%s', (identifier,))
        mycursor.execute('DELETE FROM Visit_Diagnosis WHERE DiagnosisID=%s', (identifier,))
        mycursor.execute('DELETE FROM Diagnosis WHERE DiagnosisID=%s', (identifier,))
    elif choice == '4':
        mycursor.execute('DELETE FROM StaffUpdatesRecord WHERE RecordID=%s', (identifier,))
        mycursor.execute('DELETE FROM Patient_Records WHERE RecordID=%s', (identifier,))
    else:
        raise ValueError('Invalid record type')
    db.commit()


def Sort_Group_Records(criteria, group):
    column = Filter_Column(criteria)
    if group:
        mycursor.execute('SELECT ' + column + ' AS GroupValue, COUNT(DISTINCT v.VisitID) AS VisitCount ' + """
            FROM Person p
            JOIN Visit v ON p.SSN=v.SSN
            LEFT JOIN Visit_Diagnosis vd ON v.VisitID=vd.VisitID
            LEFT JOIN Diagnosis d ON vd.DiagnosisID=d.DiagnosisID
            LEFT JOIN Department dep ON v.DepartmentID=dep.DepartmentID
            LEFT JOIN Department_Hospital dh ON dep.DepartmentID=dh.DepartmentID
            LEFT JOIN Hospital h ON dh.HospitalID=h.HospitalID
            """ + ' GROUP BY ' + column)
        return mycursor.fetchall()
    mycursor.execute("""
        SELECT p.SSN, p.Name, v.VisitID, v.VisitDate, d.DiagnosisID, d.DiagnosisName, dep.DeptName, h.HospitalName
        FROM Person p
        JOIN Visit v ON p.SSN=v.SSN
        LEFT JOIN Visit_Diagnosis vd ON v.VisitID=vd.VisitID
        LEFT JOIN Diagnosis d ON vd.DiagnosisID=d.DiagnosisID
        LEFT JOIN Department dep ON v.DepartmentID=dep.DepartmentID
        LEFT JOIN Department_Hospital dh ON dep.DepartmentID=dh.DepartmentID
        LEFT JOIN Hospital h ON dh.HospitalID=h.HospitalID
        """ + ' ORDER BY ' + column)
    return mycursor.fetchall()


def Import_Data(rows):
    for row in rows:
        mycursor.execute('INSERT INTO Person (SSN,Name,DOB,Street,City,State,Zip) VALUES (%s,%s,%s,%s,%s,%s,%s)', (row['SSN'], row['Name'], row['DOB'], row['Street'], row['City'], row['State'], row['Zip']))
        mycursor.execute('INSERT INTO Visit VALUES (%s,%s,%s,%s)', (row['VisitID'], row['VisitDate'], row['SSN'], row['DepartmentID']))
        mycursor.execute('INSERT INTO Visit_Reason VALUES (%s,%s)', (row['VisitID'], row['ReasonForVisit']))
        mycursor.execute('INSERT INTO Diagnosis VALUES (%s,%s,%s)', (row['DiagnosisID'], row['DiagnosisName'], row['Description']))
        mycursor.execute('INSERT INTO Visit_Diagnosis VALUES (%s,%s)', (row['VisitID'], row['DiagnosisID']))
    db.commit()


def Export_Data(ssn='', visit_id=''):
    mycursor.execute("""
        SELECT p.SSN, p.Name, v.VisitID, v.VisitDate, d.DiagnosisID, d.DiagnosisName, dep.DeptName, h.HospitalName
        FROM Person p
        JOIN Visit v ON p.SSN=v.SSN
        LEFT JOIN Visit_Diagnosis vd ON v.VisitID=vd.VisitID
        LEFT JOIN Diagnosis d ON vd.DiagnosisID=d.DiagnosisID
        LEFT JOIN Department dep ON v.DepartmentID=dep.DepartmentID
        LEFT JOIN Department_Hospital dh ON dep.DepartmentID=dh.DepartmentID
        LEFT JOIN Hospital h ON dh.HospitalID=h.HospitalID
        WHERE (%s = '' OR p.SSN = %s)
        AND (%s = '' OR v.VisitID = %s)
        """, (ssn,ssn,visit_id,visit_id))
    return mycursor.fetchall()


def Search_Hospital(value):
    mycursor.execute("""
        SELECT h.HospitalID,h.HospitalName,d.DepartmentID,d.DeptName
        FROM Hospital h
        LEFT JOIN Department_Hospital dh ON h.HospitalID=dh.HospitalID
        LEFT JOIN Department d ON dh.DepartmentID=d.DepartmentID
        WHERE CAST(h.HospitalID AS CHAR)=%s OR h.HospitalName LIKE %s
        """, (value,'%'+value+'%'))
    return mycursor.fetchall()


def Search_Provider(value):
    mycursor.execute("""
        SELECT p.Name,pr.ProviderID,pr.Specialty,d.DeptName
        FROM Provider pr
        JOIN Person p ON pr.SSN=p.SSN
        LEFT JOIN Department d ON pr.DepartmentID=d.DepartmentID
        WHERE CAST(pr.ProviderID AS CHAR)=%s OR pr.Specialty LIKE %s
        """, (value,'%'+value+'%'))
    return mycursor.fetchall()


def Count_Department_Visits(department='', hospital=''):
    mycursor.execute("""
        SELECT d.DepartmentID,d.DeptName,COUNT(v.VisitID) AS NumberOfVisits
        FROM Department d
        LEFT JOIN Visit v ON d.DepartmentID=v.DepartmentID
        WHERE (%s='' OR d.DepartmentID=%s) AND (%s='' OR EXISTS (SELECT 1
        FROM Department_Hospital dh
        WHERE dh.DepartmentID=d.DepartmentID AND dh.HospitalID=%s))
        GROUP BY d.DepartmentID,d.DeptName
        """, (department,department,hospital,hospital))
    return mycursor.fetchall()


def Find_Visit_Date_Range(ssn):
    mycursor.execute("""
        SELECT MIN(v.VisitDate) AS FirstVisit, MAX(v.VisitDate) AS LastVisit
        FROM Person p
        JOIN Visit v ON p.SSN=v.SSN
        WHERE p.SSN=%s
        """, (ssn,))
    return mycursor.fetchall()
