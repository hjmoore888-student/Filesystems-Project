from flask import Flask, request, jsonify, session, redirect
import Queries as sq
import secrets

app = Flask(__name__, static_folder='Front-end', static_url_path='')
app.secret_key = secrets.token_hex(32)


@app.route('/')
def home():
    return redirect('/pages/main.html')


@app.before_request
def connect():
    if request.path.startswith('/api/'):
        if request.path != '/api/login' and not session.get('ssn'):
            return jsonify(error='Please log in first'), 401
        sq.connect()


@app.teardown_request
def close(error):
    if sq.db is not None:
        sq.close()
        sq.db = None
        sq.mycursor = None


@app.post('/api/login')
def login():
    data = request.get_json()
    session.clear()
    role, ssn = sq.login(data['username'], data['password'])
    if role is None:
        return jsonify(error='Invalid username or password'), 401
    session['ssn'] = ssn
    return jsonify(ok=True, role=role, name=data['username'])


@app.get('/api/patients/search')
def searchPatients():
    return jsonify(sq.searchPatients(request.args.get('q', '')))


@app.get('/api/patients/<ssn>')
def getPatient(ssn):
    if not sq.isPatient(ssn):
        return jsonify(error='Patient not found'), 404
    return jsonify(sq.getPatient(ssn))


@app.post('/api/patients')
def createPatient():
    data = request.get_json()
    return jsonify(sq.savePatient(data, True)), 201


@app.put('/api/patients/<ssn>')
def updatePatient(ssn):
    if not sq.isPatient(ssn):
        return jsonify(error='Patient not found'), 404
    data = request.get_json()
    data['ssn'] = ssn
    return jsonify(sq.savePatient(data, False))


@app.get('/api/diagnoses')
def getDiagnoses():
    return jsonify(sq.getDiagnoses())


@app.get('/api/departments')
def getDepartments():
    return jsonify(sq.getDepartments())


@app.get('/api/visits/<int:visitId>')
def getVisit(visitId):
    if not sq.visitExists(visitId):
        return jsonify(error='Visit not found'), 404
    return jsonify(sq.getVisit(visitId))


@app.put('/api/visits/<int:visitId>')
def updateVisit(visitId):
    if not sq.visitExists(visitId):
        return jsonify(error='Visit not found'), 404
    return jsonify(sq.saveVisit(request.get_json(), visitId))


@app.get('/api/patients/<ssn>/visits')
def getVisitsForPatient(ssn):
    if not sq.isPatient(ssn):
        return jsonify(error='Patient not found'), 404
    return jsonify(sq.getVisitsForPatient(ssn))


@app.post('/api/patients/<ssn>/visits')
def createVisit(ssn):
    if not sq.isPatient(ssn):
        return jsonify(error='Patient not found'), 404
    data = request.get_json()
    data['ssn'] = ssn
    return jsonify(sq.saveVisit(data)), 201


if __name__ == '__main__':
    app.run(port=3000, threaded=False)
