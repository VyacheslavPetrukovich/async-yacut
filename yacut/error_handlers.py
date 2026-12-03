from flask import jsonify, render_template

from yacut import app, db


class InvalidAPIUsage(Exception):
    status_code = 400

    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


@app.errorhandler(InvalidAPIUsage)
def handle_api_error(error):
    return jsonify(message=error.message), error.status_code


@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_didnt_respond(error):
    db.session.rollback()
    return render_template('500.html'), 500
