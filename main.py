import Queries as sq
import mysql.connector
import csv

logged_in = False
Provider = False
Staff = False
login_ssn = None


def display(rows):
    if not rows:
        print('No matching records found.')
    for row in rows:
        print(' | '.join('{}: {}'.format(key, value) for key, value in row.items()))


def Login():
    global logged_in, Provider, Staff, login_ssn
    username = input('Please enter your username: ')
    password = input('Please enter your password: ')
    role, login_ssn = sq.Login(username, password)
    if role == 'Provider':
        Provider = True
        logged_in = True
    elif role == 'Staff':
        Staff = True
        logged_in = True
    else:
        print('Invalid username or password.')


def Add_Patient():
    if logged_in == True:
        name = input('Please enter patient name: ')
        dob = input('Please enter DOB (YYYY-MM-DD): ')
        street = input('Please enter street: ')
        city = input('Please enter city: ')
        state = input('Please enter state: ')
        zip_code = input('Please enter ZIP: ')
        ssn = input('Please enter SSN: ')
        phone = input('Please enter phone number: ')
        sq.Add_Patient(name, dob, street, city, state, zip_code, ssn, phone)
        print('Patient added.')


def Add_Visit():
    if logged_in == True:
        ssn = input('Please enter patient SSN: ')
        if sq.Is_Patient(ssn):
            visit_id = int(input('Please enter Visit ID: '))
            department = int(input('Please enter Department ID: '))
            date = input('Please enter visit date (YYYY-MM-DD): ')
            reason = input('Please enter reason for visit: ')
            sq.Add_Visit(visit_id, date, ssn, department, reason)
            print('Visit added.')
        else:
            print('Patient not found.')


def Add_Diagnosis():
    if logged_in == True:
        visit_id = int(input('Please enter Visit ID: '))
        if sq.Visit_Exists(visit_id):
            diagnosis_id = int(input('Please enter Diagnosis ID: '))
            name = input('Please enter diagnosis name: ')
            description = input('Please enter description: ')
            sq.Add_Diagnosis(visit_id, diagnosis_id, name, description)
            print('Diagnosis added.')
        else:
            print('Visit not found.')


def Add_Recommendation():
    if logged_in == True:
        diagnosis_id = int(input('Please enter Diagnosis ID: '))
        if sq.Diagnosis_Exists(diagnosis_id):
            recommendation_id = int(input('Please enter Recommendation ID: '))
            referral = input('Please enter referral: ')
            sq.Add_Recommendation(diagnosis_id, recommendation_id, referral)
            print('Recommendation added.')
        else:
            print('Diagnosis not found.')


def Search_Patient():
    if logged_in == True:
        value = input('Please enter patient SSN or name: ')
        display(sq.Search_Patient(value))


def Filter_Choice():
    print('1. Visit Date\n2. Diagnosis Name\n3. Department Name\n4. Hospital Name\n0. Exit')
    choice = input('Please choose an attribute: ')
    while choice not in ('0', '1', '2', '3', '4'):
        choice = input('Please choose an available attribute: ')
    return choice


def Search_Filter():
    if logged_in == True:
        choice = Filter_Choice()
        if choice != '0':
            value = input('Please enter filter value: ')
            display(sq.Search_Filter(choice, value))


def View_Patient_History():
    if logged_in == True:
        ssn = input('Please enter patient SSN: ')
        if sq.Is_Patient(ssn):
            visits, records = sq.View_Patient_History(ssn)
            print('Visit history:')
            display(visits)
            print('Patient records:')
            display(records)
        else:
            print('Patient not found.')


def Add_Patient_Record():
    if logged_in == True:
        ssn = input('Please enter patient SSN: ')
        record_id = int(input('Please enter Record ID: '))
        date = input('Please enter record date (YYYY-MM-DD): ')
        notes = input('Please enter notes: ')
        sq.Add_Patient_Record(record_id, date, notes, ssn)
        print('Patient record added.')


def Update_Patient_Record():
    if logged_in == True:
        if Staff == False:
            print('Only staff can update records through this option.')
            return
        staff_id = int(input('Please enter your Staff ID: '))
        record_id = int(input('Please enter Record ID: '))
        date = input('Please enter updated record date (YYYY-MM-DD): ')
        notes = input('Please enter updated notes: ')
        sq.Update_Patient_Record(staff_id, record_id, date, notes, login_ssn)
        print('Record updated.')


def Record_Choice():
    print('1. Patient\n2. Visit\n3. Diagnosis\n4. Patient Records\n0. Exit')
    choice = input('Please choose a record type: ')
    while choice not in ('0', '1', '2', '3', '4'):
        choice = input('Please choose an available record type: ')
    return choice


def Edit_Record():
    if logged_in == True:
        choice = Record_Choice()
        if choice == '0':
            return
        identifier = input('Please enter SSN or record ID: ')
        if choice != '1':
            identifier = int(identifier)
        if choice == '1':
            print('Name, DOB, Street, City, State, Zip')
        elif choice == '2':
            print('VisitDate, DepartmentID')
        elif choice == '3':
            print('DiagnosisName, Description')
        elif choice == '4':
            if not Staff:
                print('Only staff can edit patient records.')
                return
            print('RecordDate, Notes')
        attribute = input('Please enter attribute to edit: ')
        value = input('Please enter new value: ')
        sq.Edit_Record(choice, identifier, attribute, value, login_ssn)
        print('Edit completed.')


def Delete_Record():
    if logged_in == True:
        choice = Record_Choice()
        if choice == '0':
            return
        identifier = input('Please enter SSN or record ID: ')
        if choice != '1':
            identifier = int(identifier)
        confirm = input('Delete this record and its dependent relationships? (y/n): ')
        if confirm.lower() == 'y':
            sq.Delete_Record(choice, identifier)
            print('Delete completed.')


def Sort_Group_Records():
    if logged_in == True:
        choice = Filter_Choice()
        if choice != '0':
            operation = input('Enter 1 to sort or 2 to group: ')
            if operation in ('1', '2'):
                display(sq.Sort_Group_Records(choice, operation == '2'))
            else:
                print('Invalid operation.')


def Import_Data():
    if logged_in == True:
        filename = input('Please enter CSV filename: ')
        with open(filename, newline='', encoding='utf-8-sig') as file:
            rows = list(csv.DictReader(file))
        if not rows:
            print('File contains no records.')
            return
        sq.Import_Data(rows)
        print('Data imported.')


def Export_Data():
    if logged_in == True:
        ssn = input('Please enter patient SSN (blank for all): ')
        visit_id = input('Please enter Visit ID (blank for all): ')
        if visit_id:
            visit_id = str(int(visit_id))
        rows = sq.Export_Data(ssn, visit_id)
        if rows:
            filename = input('Please enter output CSV filename: ')
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            print('Data exported.')
        else:
            print('No matching records found.')


def Search_Hospital():
    if logged_in == True:
        value = input('Please enter Hospital ID or hospital name: ')
        display(sq.Search_Hospital(value))


def Search_Provider():
    if logged_in == True:
        value = input('Please enter Provider ID or specialty: ')
        display(sq.Search_Provider(value))


def Logout():
    global logged_in, Provider, Staff, login_ssn
    logged_in = False
    Provider = False
    Staff = False
    login_ssn = None
    print('Logged out.')


def Count_Department_Visits():
    if logged_in == True:
        department = input('Please enter Department ID (blank for all): ')
        hospital = input('Please enter Hospital ID (blank for all): ')
        display(sq.Count_Department_Visits(department, hospital))


def Find_Visit_Date_Range():
    if logged_in == True:
        ssn = input('Please enter patient SSN: ')
        if sq.Is_Patient(ssn):
            display(sq.Find_Visit_Date_Range(ssn))
        else:
            print('Patient not found.')


def menu():
    while True:
        try:
            if logged_in == False:
                print('\n1. Login\n0. Exit')
                choice = input('Please choose an option: ')
                if choice == '0':
                    return
                if choice == '1':
                    Login()
                continue
            print('\n1. Add Patient\n2. Add Visit\n3. Add Diagnosis\n4. Add Recommendation')
            print('5. Search Patient\n6. Search Filter\n7. View Patient History\n8. Add Patient Record')
            print('9. Update Patient Record\n10. Edit Record\n11. Delete Record\n12. Sort / Group Records')
            print('13. Import Data\n14. Export Data\n15. Search Hospital\n16. Search Provider')
            print('17. Count Department Visits\n18. Find Visit Date Range\n19. Logout\n0. Exit')
            choice = input('Please choose an option: ')
            match choice:
                case '0':
                    Logout()
                    return
                case '1': Add_Patient()
                case '2': Add_Visit()
                case '3': Add_Diagnosis()
                case '4': Add_Recommendation()
                case '5': Search_Patient()
                case '6': Search_Filter()
                case '7': View_Patient_History()
                case '8': Add_Patient_Record()
                case '9': Update_Patient_Record()
                case '10': Edit_Record()
                case '11': Delete_Record()
                case '12': Sort_Group_Records()
                case '13': Import_Data()
                case '14': Export_Data()
                case '15': Search_Hospital()
                case '16': Search_Provider()
                case '17': Count_Department_Visits()
                case '18': Find_Visit_Date_Range()
                case '19': Logout()
                case _: print('Please choose an available option.')
        except (mysql.connector.Error, ValueError, KeyError, OSError, csv.Error) as error:
            sq.db.rollback()
            print('Error:', error)


def main():
    sq.Connect()
    try:
        menu()
    finally:
        sq.Close()


if __name__ == '__main__':
    main()
