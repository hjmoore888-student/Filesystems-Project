-- Hospital System Database 

DROP DATABASE IF EXISTS hospital_provider_db;
CREATE DATABASE IF NOT EXISTS hospital_provider_db;
USE hospital_provider_db;


-- Person table

CREATE TABLE Person (
    Name VARCHAR(100) NOT NULL,
    DOB DATE NOT NULL,
    Street VARCHAR(100),
    City VARCHAR(50),
    State CHAR(2),
    Zip VARCHAR(10),
    SSN CHAR(11) PRIMARY KEY
);


-- Department table

CREATE TABLE Department (
    DepartmentID INT PRIMARY KEY,
    DeptName VARCHAR(100) NOT NULL
);


-- Hospital table

CREATE TABLE Hospital (
    HospitalID INT PRIMARY KEY,
    HospitalName VARCHAR(100) NOT NULL,
    Street VARCHAR(100),
    City VARCHAR(50),
    State CHAR(2),
    Zip VARCHAR(10)
);


-- Staff table
-- SSN identifies the staff member and references Person.

CREATE TABLE Staff (
    SSN CHAR(11) PRIMARY KEY,
    StaffID INT UNIQUE,
    Username VARCHAR(50) NOT NULL,
    Password VARCHAR(100) NOT NULL,
    Role VARCHAR(50),
    FOREIGN KEY (SSN) REFERENCES Person(SSN)
);


-- Provider table
-- SSN identifies the provider and references Person.

CREATE TABLE Provider (
    SSN CHAR(11) PRIMARY KEY,
    ProviderID INT UNIQUE,
    Username VARCHAR(50) NOT NULL,
    Password VARCHAR(100) NOT NULL,
    Specialty VARCHAR(100),
    DepartmentID INT,
    FOREIGN KEY (SSN) REFERENCES Person(SSN),
    FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID)
);


-- Patient Records table

CREATE TABLE Patient_Records (
    RecordID INT PRIMARY KEY,
    RecordDate DATE NOT NULL,
    Notes TEXT,
    SSN CHAR(11) NOT NULL,
    FOREIGN KEY (SSN) REFERENCES Person(SSN)
);


-- Visit table

CREATE TABLE Visit (
    VisitID INT PRIMARY KEY,
    VisitDate DATE NOT NULL,
    SSN CHAR(11) NOT NULL,
    DepartmentID INT,
    FOREIGN KEY (SSN) REFERENCES Person(SSN),
    FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID)
);


-- Diagnosis table

CREATE TABLE Diagnosis (
    DiagnosisID INT PRIMARY KEY,
    DiagnosisName VARCHAR(100),
    Description TEXT
);


-- Recommendation table

CREATE TABLE Recommendation (
    DiagnosisID INT,
    RecommendationID INT,
    PRIMARY KEY (DiagnosisID, RecommendationID),
    FOREIGN KEY (DiagnosisID) REFERENCES Diagnosis(DiagnosisID)
);


-- Staff Updates Record table

CREATE TABLE StaffUpdatesRecord (
    SSN CHAR(11),
    RecordID INT,
    PRIMARY KEY (SSN, RecordID),
    FOREIGN KEY (SSN) REFERENCES Staff(SSN),
    FOREIGN KEY (RecordID) REFERENCES Patient_Records(RecordID)
);


-- Visit Diagnosis table

CREATE TABLE Visit_Diagnosis (
    VisitID INT,
    DiagnosisID INT,
    PRIMARY KEY (VisitID, DiagnosisID),
    FOREIGN KEY (VisitID) REFERENCES Visit(VisitID),
    FOREIGN KEY (DiagnosisID) REFERENCES Diagnosis(DiagnosisID)
);


-- Department Hospital table

CREATE TABLE Department_Hospital (
    DepartmentID INT,
    HospitalID INT,
    PRIMARY KEY (DepartmentID, HospitalID),
    FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID),
    FOREIGN KEY (HospitalID) REFERENCES Hospital(HospitalID)
);


-- Person Phone table

CREATE TABLE Person_Phone (
    SSN CHAR(11),
    PhoneNumber VARCHAR(20),
    PRIMARY KEY (SSN, PhoneNumber),
    FOREIGN KEY (SSN) REFERENCES Person(SSN)
);


-- Visit Reason table

CREATE TABLE Visit_Reason (
    VisitID INT,
    ReasonForVisit VARCHAR(300),
    PRIMARY KEY (VisitID, ReasonForVisit),
    FOREIGN KEY (VisitID) REFERENCES Visit(VisitID)
);


-- Recommendation Referral table

CREATE TABLE Recommendation_Referral (
    DiagnosisID INT,
    RecommendationID INT,
    Referral VARCHAR(300),
    PRIMARY KEY (DiagnosisID, RecommendationID, Referral),
    FOREIGN KEY (DiagnosisID, RecommendationID)
        REFERENCES Recommendation(DiagnosisID, RecommendationID)
);

-- insert data 

-- Person data

INSERT INTO Person
(Name, DOB, Street, City, State, Zip, SSN)
VALUES
('Nathan Scott', '1980-04-15', '123 Main St', 'Rolla', 'MO', '65401', '622-34-7849'),
('Haley James', '1980-08-22', '456 Oak St', 'Rolla', 'MO', '65401', '622-34-4655'),
('Peyton Sawyer', '1980-02-10', '789 Pine St', 'Rolla', 'MO', '65401', '622-34-8399'),
('Brooke Davis', '1980-11-05', '321 Elm St', 'Rolla', 'MO', '65401', '622-34-8494'),
('Lucas Scott', '1980-06-18', '654 Maple St', 'Rolla', 'MO', '65401', '622-34-3333'),
('Lorelai Gilmore', '1978-09-30', '987 Cedar St', 'Rolla', 'MO', '65401', '622-34-5523'),
('Rory Gilmore', '1994-12-12', '246 Birch St', 'Rolla', 'MO', '65401', '222-33-8962'),
('Rick Grimes', '1972-03-25', '135 Walnut St', 'Rolla', 'MO', '65401', '333-44-5555');


-- Department data

INSERT INTO Department
(DepartmentID, DeptName)
VALUES
(1, 'Cardiology'),
(2, 'Family Medicine'),
(3, 'Neurology'),
(4, 'Emergency Medicine');


-- Hospital data

INSERT INTO Hospital
(HospitalID, HospitalName, Street, City, State, Zip)
VALUES
(633, 'Rolla Medical Center', '100 Hospital Dr', 'Rolla', 'MO', '65401'),
(611, 'St. James Hospital', '200 Health Ave', 'St. James', 'MO', '65559');


-- Staff data

INSERT INTO Staff
(SSN, StaffID, Username, Password, Role)
VALUES
('622-34-7849', 101, 'jsmith', 'DEMO', 'Administrator'),
('622-34-8494', 104, 'bdavis', 'DEMO', 'Nurse');


-- Provider data

INSERT INTO Provider
(SSN, ProviderID, Username, Password, Specialty, DepartmentID)
VALUES
('622-34-4655', 201, 'hjames', 'DEMO_HASH', 'Cardiology', 1),
('622-34-8399', 202, 'psawyer', 'DEMO_HASH', 'Family Medicine', 2),
('622-34-5523', 206, 'lgilmore', 'DEMO_HASH', 'Neurology', 3);


-- Patient Records data

INSERT INTO Patient_Records
(RecordID, RecordDate, Notes, SSN)
VALUES
(1, '2026-01-10', 'Patient reported chest discomfort.', '622-34-3333'),
(2, '2026-02-15', 'Patient reported frequent headaches.', '222-33-8962'),
(3, '2026-03-20', 'Patient came in for a routine checkup.', '333-44-5555');


-- Visit data

INSERT INTO Visit
(VisitID, VisitDate, SSN, DepartmentID)
VALUES
(1, '2026-01-10', '622-34-3333', 1),
(2, '2026-02-15', '222-33-8962', 3),
(3, '2026-03-20', '333-44-5555', 2),
(4, '2026-04-05', '622-34-3333', 1);


-- Diagnosis data

INSERT INTO Diagnosis
(DiagnosisID, DiagnosisName, Description)
VALUES
(1, 'Hypertension', 'High blood pressure.'),
(2, 'Migraine', 'Recurring severe headaches.'),
(3, 'Common Cold', 'Viral upper respiratory infection.');


-- Recommendation data

INSERT INTO Recommendation
(DiagnosisID, RecommendationID)
VALUES
(1, 101),
(2, 102),
(3, 103);


-- Staff Updates Record data

INSERT INTO StaffUpdatesRecord
(SSN, RecordID)
VALUES
('622-34-7849', 1),
('622-34-8494', 2),
('622-34-8494', 3);


-- Visit Diagnosis data

INSERT INTO Visit_Diagnosis
(VisitID, DiagnosisID)
VALUES
(1, 1),
(2, 2),
(3, 3),
(4, 1);


-- Department Hospital data

INSERT INTO Department_Hospital
(DepartmentID, HospitalID)
VALUES
(1, 633),
(2, 633),
(3, 611),
(4, 611);


-- Person Phone data

INSERT INTO Person_Phone
(SSN, PhoneNumber)
VALUES
('622-34-7849', '573-555-1001'),
('622-34-4655', '573-555-1002'),
('622-34-8494', '573-555-1004'),
('622-34-3333', '573-555-1005'),
('222-33-8962', '573-555-1007'),
('333-44-5555', '573-555-1008');


-- Visit Reason data

INSERT INTO Visit_Reason
(VisitID, ReasonForVisit)
VALUES
(1, 'Chest discomfort'),
(2, 'Frequent headaches'),
(3, 'Routine checkup'),
(4, 'Blood pressure follow-up');


-- Recommendation Referral data

INSERT INTO Recommendation_Referral
(DiagnosisID, RecommendationID, Referral)
VALUES
(1, 101, 'Cardiology follow-up'),
(2, 102, 'Neurology consultation'),
(3, 103, 'Primary care follow-up');


-- INSERT, UPDATE, and DELETE Examples 


-- INSERT example:
-- Add a new person

-- INSERT INTO Person
-- (Name, DOB, Street, City, State, Zip, SSN)

-- VALUES
-- ('David Anderson', '1995-07-12', '555 Park St',
-- 'Rolla', 'MO', '65401', '444-55-6666');


-- UPDATE example:
-- Update a person's address.

-- UPDATE Person
-- SET Street = '600 New Street'
-- WHERE SSN = '622-34-3333';

-- DELETE example:
-- Delete a phone number from a person's record.

-- DELETE FROM Person_Phone
-- WHERE SSN = '333-44-5555'
-- AND PhoneNumber = '573-555-1008';

-- Display patient names, visit dates, and departments.

SELECT
    Person.Name,
    Visit.VisitDate,
    Department.DeptName
FROM Visit
JOIN Person
    ON Visit.SSN = Person.SSN
JOIN Department
    ON Visit.DepartmentID = Department.DepartmentID;


-- Display patient names and their diagnoses.

SELECT
    Person.Name,
    Visit.VisitDate,
    Diagnosis.DiagnosisName
FROM Person
JOIN Visit
    ON Person.SSN = Visit.SSN
JOIN Visit_Diagnosis
    ON Visit.VisitID = Visit_Diagnosis.VisitID
JOIN Diagnosis
    ON Visit_Diagnosis.DiagnosisID = Diagnosis.DiagnosisID;


-- Display staff members and the patient records they updated.

SELECT
    Person.Name AS StaffName,
    Staff.StaffID,
    Patient_Records.RecordID,
    Patient_Records.RecordDate
FROM Staff
JOIN Person
    ON Staff.SSN = Person.SSN
JOIN StaffUpdatesRecord
    ON Staff.SSN = StaffUpdatesRecord.SSN
JOIN Patient_Records
    ON StaffUpdatesRecord.RecordID = Patient_Records.RecordID;

-- Display providers and their departments.

SELECT
    Person.Name AS ProviderName,
    Provider.ProviderID,
    Provider.Specialty,
    Department.DeptName
FROM Provider
JOIN Person
    ON Provider.SSN = Person.SSN
JOIN Department
    ON Provider.DepartmentID = Department.DepartmentID;

-- Aggregation Queries 
-- Count the number of visits.

SELECT COUNT(*) AS TotalVisits
FROM Visit;

-- Count visits for each department.

SELECT
    Department.DeptName,
    COUNT(Visit.VisitID) AS NumberOfVisits
FROM Department
LEFT JOIN Visit
    ON Department.DepartmentID = Visit.DepartmentID
GROUP BY Department.DepartmentID, Department.DeptName;



-- Find the earliest and latest visit dates.

SELECT
    MIN(VisitDate) AS FirstVisit,
    MAX(VisitDate) AS LastVisit
FROM Visit;



-- Find the average age of people who have had visits.

SELECT
    AVG(TIMESTAMPDIFF(YEAR, Person.DOB, CURDATE())) AS AveragePatientAge
FROM Person
JOIN Visit
    ON Person.SSN = Visit.SSN;



-- integrity checks 

-- Find visits that do not have a matching person.

SELECT Visit.VisitID
FROM Visit
LEFT JOIN Person
    ON Visit.SSN = Person.SSN
WHERE Person.SSN IS NULL;


-- Find patient records that do not have a matching person.

SELECT Patient_Records.RecordID
FROM Patient_Records
LEFT JOIN Person
    ON Patient_Records.SSN = Person.SSN
WHERE Person.SSN IS NULL;



