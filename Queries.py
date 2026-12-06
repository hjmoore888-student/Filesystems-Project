import mysql.connector
import os

db = None
mycursor = None


def connect():
    global db, mycursor
    db = mysql.connector.connect(
        host="localhost",
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database="hospital_provider_db"
    )
    mycursor = db.cursor(dictionary=True)


def close():
    db.rollback()
    mycursor.close()
    db.close()


def visitExists(visitId):
    mycursor.execute('SELECT VisitID FROM Visit WHERE VisitID = %s', (visitId,))
    return len(mycursor.fetchall()) > 0


def diagnosisExists(diagnosisId):
    mycursor.execute('SELECT DiagnosisID FROM Diagnosis WHERE DiagnosisID = %s', (diagnosisId,))
    return len(mycursor.fetchall()) > 0


def login(username, password):
    mycursor.execute('SELECT SSN FROM Provider WHERE Username = %s AND BINARY Password = %s', (username, password))
    rows = mycursor.fetchall()
    if len(rows) == 1:
        return 'Provider', rows[0]['SSN']

    mycursor.execute('SELECT SSN FROM Staff WHERE Username = %s AND BINARY Password = %s', (username, password))
    rows = mycursor.fetchall()
    if len(rows) == 1:
        return 'Staff', rows[0]['SSN']
    return None, None


def searchPatients(q):
    mycursor.execute("""
        SELECT Person.SSN AS ssn, Person.Name AS name, Person.DOB AS dob,
               Person.Street AS street, Person.City AS city, Person.State AS state,
               Person.Zip AS zip, Person_Phone.PhoneNumber AS phone
        FROM Person
        LEFT JOIN Person_Phone ON Person.SSN = Person_Phone.SSN
        WHERE Person.SSN NOT IN (SELECT SSN FROM Staff)
        AND Person.SSN NOT IN (SELECT SSN FROM Provider)
        AND (Person.SSN = %s OR Person.Name LIKE %s)
        """, (q, '%' + q + '%'))
    return mycursor.fetchall()


def isPatient(ssn):
    mycursor.execute("""
        SELECT SSN
        FROM Person
        WHERE SSN = %s
        AND SSN NOT IN (SELECT SSN FROM Staff)
        AND SSN NOT IN (SELECT SSN FROM Provider)
        """, (ssn,))
    return len(mycursor.fetchall()) > 0


def createPatient(name, dob, street, city, state, zip, ssn, phone):
    mycursor.execute('INSERT INTO Person (Name, DOB, Street, City, State, Zip, SSN) VALUES (%s,%s,%s,%s,%s,%s,%s)', (name, dob, street, city, state, zip, ssn))
    if phone:
        mycursor.execute('INSERT INTO Person_Phone VALUES (%s,%s)', (ssn, phone))
    db.commit()


def createVisit(visitId, visitDate, ssn, departmentId, reasonForVisit):
    mycursor.execute('INSERT INTO Visit VALUES (%s,%s,%s,%s)', (visitId,visitDate,ssn,departmentId))
    mycursor.execute('INSERT INTO Visit_Reason VALUES (%s,%s)', (visitId,reasonForVisit))
    db.commit()


def addDiagnosis(visitId, diagnosisId, name, description):
    mycursor.execute('INSERT INTO Diagnosis VALUES (%s,%s,%s)', (diagnosisId,name,description))
    mycursor.execute('INSERT INTO Visit_Diagnosis VALUES (%s,%s)', (visitId,diagnosisId))
    db.commit()


def addRecommendation(diagnosisId, recommendationId, referral):
    mycursor.execute('INSERT INTO Recommendation VALUES (%s,%s)', (diagnosisId,recommendationId))
    mycursor.execute('INSERT INTO Recommendation_Referral VALUES (%s,%s,%s)', (diagnosisId,recommendationId,referral))
    db.commit()


def filterColumn(criteria):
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


def searchFilter(criteria, value):
    mycursor.execute("""
        SELECT p.SSN AS ssn, p.Name AS name, v.VisitID AS visitId,
               v.VisitDate AS visitDate, v.DepartmentID AS departmentId,
               d.DiagnosisID AS diagnosisId, d.DiagnosisName AS diagnosisName,
               dep.DeptName AS department, h.HospitalName AS hospitalName
        FROM Person p
        JOIN Visit v ON p.SSN=v.SSN
        LEFT JOIN Visit_Diagnosis vd ON v.VisitID=vd.VisitID
        LEFT JOIN Diagnosis d ON vd.DiagnosisID=d.DiagnosisID
        LEFT JOIN Department dep ON v.DepartmentID=dep.DepartmentID
        LEFT JOIN Department_Hospital dh ON dep.DepartmentID=dh.DepartmentID
        LEFT JOIN Hospital h ON dh.HospitalID=h.HospitalID
        """ + ' WHERE ' + filterColumn(criteria) + ' = %s', (value,))
    return mycursor.fetchall()


def viewPatientHistory(ssn):
    mycursor.execute("""
        SELECT p.SSN AS ssn, p.Name AS name, v.VisitID AS visitId,
               v.VisitDate AS visitDate, v.DepartmentID AS departmentId,
               vr.ReasonForVisit AS reasonForVisit, d.DiagnosisID AS diagnosisId,
               d.DiagnosisName AS diagnosisName, d.Description AS description,
               r.RecommendationID AS recommendationId, rr.Referral AS referral,
               dep.DeptName AS department, h.HospitalName AS hospitalName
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
    mycursor.execute('SELECT pr.RecordID AS recordId, pr.RecordDate AS recordDate, pr.Notes AS notes, pr.SSN AS ssn FROM Person p JOIN Patient_Records pr ON p.SSN=pr.SSN WHERE p.SSN=%s', (ssn,))
    records = mycursor.fetchall()
    return visits, records


def addPatientRecord(recordId, recordDate, notes, ssn):
    if not isPatient(ssn):
        raise ValueError('Patient not found')
    mycursor.execute('INSERT INTO Patient_Records VALUES (%s,%s,%s,%s)', (recordId,recordDate,notes,ssn))
    db.commit()


def updatePatientRecord(staffId, recordId, recordDate, notes, loginSsn):
    mycursor.execute('SELECT SSN FROM Staff WHERE StaffID=%s AND SSN=%s', (staffId,loginSsn))
    staff = mycursor.fetchall()
    if not staff:
        raise ValueError('Use your own staff ID')
    mycursor.execute('UPDATE Patient_Records SET RecordDate=%s, Notes=%s WHERE RecordID=%s', (recordDate,notes,recordId))
    mycursor.execute('INSERT INTO StaffUpdatesRecord VALUES (%s,%s) ON DUPLICATE KEY UPDATE RecordID=RecordID', (loginSsn,recordId))
    db.commit()


def editRecord(choice, identifier, attribute, value, staffSsn=None):
    if choice == '1':
        if not isPatient(identifier):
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
        mycursor.execute('INSERT INTO StaffUpdatesRecord VALUES (%s,%s) ON DUPLICATE KEY UPDATE RecordID=RecordID', (staffSsn, identifier))
    else:
        raise ValueError('Invalid record type')
    db.commit()


def deleteRecord(choice, identifier):
    if choice == '1':
        if not isPatient(identifier):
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


def sortGroupRecords(criteria, group):
    column = filterColumn(criteria)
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
        SELECT p.SSN AS ssn, p.Name AS name, v.VisitID AS visitId,
               v.VisitDate AS visitDate, v.DepartmentID AS departmentId,
               d.DiagnosisID AS diagnosisId, d.DiagnosisName AS diagnosisName,
               dep.DeptName AS department, h.HospitalName AS hospitalName
        FROM Person p
        JOIN Visit v ON p.SSN=v.SSN
        LEFT JOIN Visit_Diagnosis vd ON v.VisitID=vd.VisitID
        LEFT JOIN Diagnosis d ON vd.DiagnosisID=d.DiagnosisID
        LEFT JOIN Department dep ON v.DepartmentID=dep.DepartmentID
        LEFT JOIN Department_Hospital dh ON dep.DepartmentID=dh.DepartmentID
        LEFT JOIN Hospital h ON dh.HospitalID=h.HospitalID
        """ + ' ORDER BY ' + column)
    return mycursor.fetchall()


def importData(rows):
    for row in rows:
        mycursor.execute('INSERT INTO Person (SSN,Name,DOB,Street,City,State,Zip) VALUES (%s,%s,%s,%s,%s,%s,%s)', (row['SSN'], row['Name'], row['DOB'], row['Street'], row['City'], row['State'], row['Zip']))
        mycursor.execute('INSERT INTO Visit VALUES (%s,%s,%s,%s)', (row['VisitID'], row['VisitDate'], row['SSN'], row['DepartmentID']))
        mycursor.execute('INSERT INTO Visit_Reason VALUES (%s,%s)', (row['VisitID'], row['ReasonForVisit']))
        mycursor.execute('INSERT INTO Diagnosis VALUES (%s,%s,%s)', (row['DiagnosisID'], row['DiagnosisName'], row['Description']))
        mycursor.execute('INSERT INTO Visit_Diagnosis VALUES (%s,%s)', (row['VisitID'], row['DiagnosisID']))
    db.commit()


def exportData(ssn='', visitId=''):
    mycursor.execute("""
        SELECT p.SSN AS ssn, p.Name AS name, v.VisitID AS visitId,
               v.VisitDate AS visitDate, v.DepartmentID AS departmentId,
               d.DiagnosisID AS diagnosisId, d.DiagnosisName AS diagnosisName,
               dep.DeptName AS department, h.HospitalName AS hospitalName
        FROM Person p
        JOIN Visit v ON p.SSN=v.SSN
        LEFT JOIN Visit_Diagnosis vd ON v.VisitID=vd.VisitID
        LEFT JOIN Diagnosis d ON vd.DiagnosisID=d.DiagnosisID
        LEFT JOIN Department dep ON v.DepartmentID=dep.DepartmentID
        LEFT JOIN Department_Hospital dh ON dep.DepartmentID=dh.DepartmentID
        LEFT JOIN Hospital h ON dh.HospitalID=h.HospitalID
        WHERE (%s = '' OR p.SSN = %s)
        AND (%s = '' OR v.VisitID = %s)
        """, (ssn,ssn,visitId,visitId))
    return mycursor.fetchall()


def searchHospital(value):
    mycursor.execute("""
        SELECT h.HospitalID,h.HospitalName,d.DepartmentID,d.DeptName
        FROM Hospital h
        LEFT JOIN Department_Hospital dh ON h.HospitalID=dh.HospitalID
        LEFT JOIN Department d ON dh.DepartmentID=d.DepartmentID
        WHERE CAST(h.HospitalID AS CHAR)=%s OR h.HospitalName LIKE %s
        """, (value,'%'+value+'%'))
    return mycursor.fetchall()


def searchProvider(value):
    mycursor.execute("""
        SELECT p.Name,pr.ProviderID,pr.Specialty,d.DeptName
        FROM Provider pr
        JOIN Person p ON pr.SSN=p.SSN
        LEFT JOIN Department d ON pr.DepartmentID=d.DepartmentID
        WHERE CAST(pr.ProviderID AS CHAR)=%s OR pr.Specialty LIKE %s
        """, (value,'%'+value+'%'))
    return mycursor.fetchall()


def countDepartmentVisits(departmentId='', hospitalId=''):
    mycursor.execute("""
        SELECT d.DepartmentID,d.DeptName,COUNT(v.VisitID) AS NumberOfVisits
        FROM Department d
        LEFT JOIN Visit v ON d.DepartmentID=v.DepartmentID
        WHERE (%s='' OR d.DepartmentID=%s) AND (%s='' OR EXISTS (SELECT 1
        FROM Department_Hospital dh
        WHERE dh.DepartmentID=d.DepartmentID AND dh.HospitalID=%s))
        GROUP BY d.DepartmentID,d.DeptName
        """, (departmentId,departmentId,hospitalId,hospitalId))
    return mycursor.fetchall()


def findVisitDateRange(ssn):
    mycursor.execute("""
        SELECT MIN(v.VisitDate) AS FirstVisit, MAX(v.VisitDate) AS LastVisit
        FROM Person p
        JOIN Visit v ON p.SSN=v.SSN
        WHERE p.SSN=%s
        """, (ssn,))
    return mycursor.fetchall()


def getPatient(ssn):
    mycursor.execute('SELECT SSN AS ssn, Name AS name, DOB AS dob, Street AS street, City AS city, State AS state, Zip AS zip FROM Person WHERE SSN=%s', (ssn,))
    patient = mycursor.fetchone()
    patient['dob'] = str(patient['dob'])
    mycursor.execute('SELECT PhoneNumber FROM Person_Phone WHERE SSN=%s ORDER BY PhoneNumber', (ssn,))
    patient['phones'] = [row['PhoneNumber'] for row in mycursor.fetchall()]
    mycursor.execute('SELECT Notes FROM Patient_Records WHERE SSN=%s ORDER BY RecordDate DESC, RecordID DESC LIMIT 1', (ssn,))
    record = mycursor.fetchone()
    patient['notes'] = record['Notes'] if record else ''
    return patient


def savePatient(p, new):
    ssn = p['ssn']
    if new:
        mycursor.execute('INSERT INTO Person (Name,DOB,Street,City,State,Zip,SSN) VALUES (%s,%s,%s,%s,%s,%s,%s)', (p['name'],p['dob'],p['street'],p['city'],p['state'],p['zip'],ssn))
    else:
        mycursor.execute('UPDATE Person SET Name=%s,DOB=%s,Street=%s,City=%s,State=%s,Zip=%s WHERE SSN=%s', (p['name'],p['dob'],p['street'],p['city'],p['state'],p['zip'],ssn))
    # The form edits only the first phone number.
    mycursor.execute('SELECT PhoneNumber FROM Person_Phone WHERE SSN=%s ORDER BY PhoneNumber LIMIT 1', (ssn,))
    phone = mycursor.fetchone()
    if phone:
        mycursor.execute('DELETE FROM Person_Phone WHERE SSN=%s AND PhoneNumber=%s', (ssn,phone['PhoneNumber']))
    for phone in p['phones']:
        mycursor.execute('INSERT IGNORE INTO Person_Phone VALUES (%s,%s)', (ssn,phone))
    mycursor.execute('SELECT RecordID, Notes FROM Patient_Records WHERE SSN=%s ORDER BY RecordDate DESC, RecordID DESC LIMIT 1', (ssn,))
    record = mycursor.fetchone()
    if p['notes'] != (record['Notes'] if record else ''):
        mycursor.execute('SELECT COALESCE(MAX(RecordID),0)+1 AS id FROM Patient_Records')
        recordId = mycursor.fetchone()['id']
        mycursor.execute('INSERT INTO Patient_Records VALUES (%s,CURDATE(),%s,%s)', (recordId,p['notes'],ssn))
    db.commit()
    return getPatient(ssn)


def getDiagnoses():
    mycursor.execute('SELECT DiagnosisID AS id, DiagnosisName AS name, Description AS description FROM Diagnosis')
    return mycursor.fetchall()


def getDepartments():
    mycursor.execute('SELECT DepartmentID AS id, DeptName AS name FROM Department')
    return mycursor.fetchall()


def getVisit(visitId):
    mycursor.execute('''SELECT v.VisitID AS visitId, v.SSN AS ssn, p.Name AS name,
        v.VisitDate AS visitDate, v.DepartmentID AS departmentId, d.DeptName AS department
        FROM Visit v JOIN Person p ON v.SSN=p.SSN
        LEFT JOIN Department d ON v.DepartmentID=d.DepartmentID WHERE v.VisitID=%s''', (visitId,))
    visit = mycursor.fetchone()
    visit['visitDate'] = str(visit['visitDate'])
    mycursor.execute('SELECT ReasonForVisit FROM Visit_Reason WHERE VisitID=%s', (visitId,))
    visit['reasons'] = [row['ReasonForVisit'] for row in mycursor.fetchall()]
    mycursor.execute('''SELECT d.DiagnosisID AS id, d.DiagnosisName AS name FROM Diagnosis d
        JOIN Visit_Diagnosis vd ON d.DiagnosisID=vd.DiagnosisID WHERE vd.VisitID=%s''', (visitId,))
    visit['diagnoses'] = mycursor.fetchall()
    mycursor.execute('''SELECT DISTINCT rr.Referral FROM Recommendation_Referral rr
        JOIN Visit_Diagnosis vd ON rr.DiagnosisID=vd.DiagnosisID WHERE vd.VisitID=%s''', (visitId,))
    visit['recommendations'] = [row['Referral'] for row in mycursor.fetchall()]
    return visit


def getVisitsForPatient(ssn):
    mycursor.execute('SELECT VisitID FROM Visit WHERE SSN=%s', (ssn,))
    rows = mycursor.fetchall()
    visits = []
    for row in rows:
        visits.append(getVisit(row['VisitID']))
    return visits


def saveVisit(v, visitId=None):
    if visitId is None:
        mycursor.execute('SELECT COALESCE(MAX(VisitID),0)+1 AS id FROM Visit')
        visitId = mycursor.fetchone()['id']
        mycursor.execute('INSERT INTO Visit VALUES (%s,%s,%s,%s)', (visitId,v['visitDate'],v['ssn'],v['departmentId']))
    else:
        mycursor.execute('UPDATE Visit SET VisitDate=%s, DepartmentID=%s WHERE VisitID=%s', (v['visitDate'],v['departmentId'],visitId))
        mycursor.execute('DELETE FROM Visit_Reason WHERE VisitID=%s', (visitId,))
        mycursor.execute('DELETE FROM Visit_Diagnosis WHERE VisitID=%s', (visitId,))
    for reason in v['reasons']:
        mycursor.execute('INSERT INTO Visit_Reason VALUES (%s,%s)', (visitId,reason))
    for diagnosis in v['diagnoses']:
        mycursor.execute('INSERT INTO Visit_Diagnosis VALUES (%s,%s)', (visitId,diagnosis['id']))
    db.commit()
    return getVisit(visitId)
