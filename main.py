import Queries as sq
import mysql.connector
import csv

loggedIn = False
provider = False
staff = False
loginSsn = None


def display(rows):
    if not rows:
        print('No matching records found.')
    for row in rows:
        print(' | '.join('{}: {}'.format(key, value) for key, value in row.items()))


def login():
    global loggedIn, provider, staff, loginSsn
    username = input('Please enter your username: ')
    password = input('Please enter your password: ')
    role, loginSsn = sq.login(username, password)
    if role == 'Provider':
        provider = True
        loggedIn = True
    elif role == 'Staff':
        staff = True
        loggedIn = True
    else:
        print('Invalid username or password.')


def createPatient():
    if loggedIn == True:
        name = input('Please enter patient name: ')
        dob = input('Please enter Date of Birth (YYYY-MM-DD): ')
        street = input('Please enter street: ')
        city = input('Please enter city: ')
        state = input('Please enter state: ')
        zip = input('Please enter Zip: ')
        ssn = input('Please enter SSN: ')
        phone = input('Please enter Primary Phone: ')
        sq.createPatient(name, dob, street, city, state, zip, ssn, phone)
        print('Patient added.')


def createVisit():
    if loggedIn == True:
        ssn = input('Please enter patient SSN: ')
        if sq.isPatient(ssn):
            visitId = int(input('Please enter Visit ID: '))
            departmentId = int(input('Please enter Department ID: '))
            visitDate = input('Please enter visit date (YYYY-MM-DD): ')
            reasonForVisit = input('Please enter Reason for Visit: ')
            sq.createVisit(visitId, visitDate, ssn, departmentId, reasonForVisit)
            print('Visit added.')
        else:
            print('Patient not found.')


def addDiagnosis():
    if loggedIn == True:
        visitId = int(input('Please enter Visit ID: '))
        if sq.visitExists(visitId):
            diagnosisId = int(input('Please enter Diagnosis ID: '))
            name = input('Please enter diagnosis name: ')
            description = input('Please enter description: ')
            sq.addDiagnosis(visitId, diagnosisId, name, description)
            print('Diagnosis added.')
        else:
            print('Visit not found.')


def addRecommendation():
    if loggedIn == True:
        diagnosisId = int(input('Please enter Diagnosis ID: '))
        if sq.diagnosisExists(diagnosisId):
            recommendationId = int(input('Please enter Recommendation ID: '))
            referral = input('Please enter recommendation referral: ')
            sq.addRecommendation(diagnosisId, recommendationId, referral)
            print('Recommendation added.')
        else:
            print('Diagnosis not found.')


def searchPatients():
    if loggedIn == True:
        q = input('Please enter Name or SSN: ')
        display(sq.searchPatients(q))


def filterChoice():
    print('1. Visit Date\n2. Diagnosis Name\n3. Department Name\n4. Hospital Name\n0. Exit')
    choice = input('Please choose an attribute: ')
    while choice not in ('0', '1', '2', '3', '4'):
        choice = input('Please choose an available attribute: ')
    return choice


def searchFilter():
    if loggedIn == True:
        choice = filterChoice()
        if choice != '0':
            value = input('Please enter filter value: ')
            display(sq.searchFilter(choice, value))


def viewPatientHistory():
    if loggedIn == True:
        ssn = input('Please enter patient SSN: ')
        if sq.isPatient(ssn):
            visits, records = sq.viewPatientHistory(ssn)
            print('Visits:')
            display(visits)
            print('Patient records:')
            display(records)
        else:
            print('Patient not found.')


def addPatientRecord():
    if loggedIn == True:
        ssn = input('Please enter patient SSN: ')
        recordId = int(input('Please enter Record ID: '))
        recordDate = input('Please enter record date (YYYY-MM-DD): ')
        notes = input('Please enter notes: ')
        sq.addPatientRecord(recordId, recordDate, notes, ssn)
        print('Patient record added.')


def updatePatientRecord():
    if loggedIn == True:
        if staff == False:
            print('Only staff can update records through this option.')
            return
        staffId = int(input('Please enter your Staff ID: '))
        recordId = int(input('Please enter Record ID: '))
        recordDate = input('Please enter updated record date (YYYY-MM-DD): ')
        notes = input('Please enter updated notes: ')
        sq.updatePatientRecord(staffId, recordId, recordDate, notes, loginSsn)
        print('Record updated.')


def recordChoice():
    print('1. Patient\n2. Visit\n3. Diagnosis\n4. Patient Records\n0. Exit')
    choice = input('Please choose a record type: ')
    while choice not in ('0', '1', '2', '3', '4'):
        choice = input('Please choose an available record type: ')
    return choice


def editRecord():
    if loggedIn == True:
        choice = recordChoice()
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
            if not staff:
                print('Only staff can edit patient records.')
                return
            print('RecordDate, Notes')
        attribute = input('Please enter attribute to edit: ')
        value = input('Please enter new value: ')
        sq.editRecord(choice, identifier, attribute, value, loginSsn)
        print('Edit completed.')


def deleteRecord():
    if loggedIn == True:
        choice = recordChoice()
        if choice == '0':
            return
        identifier = input('Please enter SSN or record ID: ')
        if choice != '1':
            identifier = int(identifier)
        confirm = input('Delete this record and its dependent relationships? (y/n): ')
        if confirm.lower() == 'y':
            sq.deleteRecord(choice, identifier)
            print('Delete completed.')


def sortGroupRecords():
    if loggedIn == True:
        choice = filterChoice()
        if choice != '0':
            operation = input('Enter 1 to sort or 2 to group: ')
            if operation in ('1', '2'):
                display(sq.sortGroupRecords(choice, operation == '2'))
            else:
                print('Invalid operation.')


def importData():
    if loggedIn == True:
        filename = input('Please enter CSV filename: ')
        with open(filename, newline='', encoding='utf-8-sig') as file:
            rows = list(csv.DictReader(file))
        if not rows:
            print('File contains no records.')
            return
        sq.importData(rows)
        print('Data imported.')


def exportData():
    if loggedIn == True:
        ssn = input('Please enter patient SSN (blank for all): ')
        visitId = input('Please enter Visit ID (blank for all): ')
        if visitId:
            visitId = str(int(visitId))
        rows = sq.exportData(ssn, visitId)
        if rows:
            filename = input('Please enter output CSV filename: ')
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            print('Data exported.')
        else:
            print('No matching records found.')


def searchHospital():
    if loggedIn == True:
        value = input('Please enter Hospital ID or hospital name: ')
        display(sq.searchHospital(value))


def searchProvider():
    if loggedIn == True:
        value = input('Please enter Provider ID or specialty: ')
        display(sq.searchProvider(value))


def logout():
    global loggedIn, provider, staff, loginSsn
    loggedIn = False
    provider = False
    staff = False
    loginSsn = None
    print('Logged out.')


def countDepartmentVisits():
    if loggedIn == True:
        departmentId = input('Please enter Department ID (blank for all): ')
        hospitalId = input('Please enter Hospital ID (blank for all): ')
        display(sq.countDepartmentVisits(departmentId, hospitalId))


def findVisitDateRange():
    if loggedIn == True:
        ssn = input('Please enter patient SSN: ')
        if sq.isPatient(ssn):
            display(sq.findVisitDateRange(ssn))
        else:
            print('Patient not found.')


def menu():
    while True:
        try:
            if loggedIn == False:
                print('\n1. Login\n0. Exit')
                choice = input('Please choose an option: ')
                if choice == '0':
                    return
                if choice == '1':
                    login()
                continue
            print('\n1. Create Patient\n2. Add Visit\n3. Add Diagnosis\n4. Add Recommendation')
            print('5. Search for Previous Patient\n6. Search Filter\n7. View Visits and Patient Records\n8. Add Patient Record')
            print('9. Update Patient Record\n10. Edit Record\n11. Delete Record\n12. Sort / Group Records')
            print('13. Import Data\n14. Export Data\n15. Search Hospital\n16. Search Provider')
            print('17. Count Department Visits\n18. Find Visit Date Range\n19. Logout\n0. Exit')
            choice = input('Please choose an option: ')
            match choice:
                case '0':
                    logout()
                    return
                case '1': createPatient()
                case '2': createVisit()
                case '3': addDiagnosis()
                case '4': addRecommendation()
                case '5': searchPatients()
                case '6': searchFilter()
                case '7': viewPatientHistory()
                case '8': addPatientRecord()
                case '9': updatePatientRecord()
                case '10': editRecord()
                case '11': deleteRecord()
                case '12': sortGroupRecords()
                case '13': importData()
                case '14': exportData()
                case '15': searchHospital()
                case '16': searchProvider()
                case '17': countDepartmentVisits()
                case '18': findVisitDateRange()
                case '19': logout()
                case _: print('Please choose an available option.')
        except (mysql.connector.Error, ValueError, KeyError, OSError, csv.Error) as error:
            sq.db.rollback()
            print('Error:', error)


def main():
    sq.connect()
    menu()
    sq.close()


if __name__ == "__main__":
    main()
