from flask import jsonify
from werkzeug.exceptions import HTTPException
from utils.helpers import error_response

def register_error_handlers(app):
    @app.errorhandler(Exception)
    def handle_exception(e):
        # Pass through HTTP errors
        if isinstance(e, HTTPException):
            return error_response(e.description, e.code)

        # Log non-HTTP exceptions
        app.logger.error(f"Unhandled Exception: {str(e)}", exc_info=True)
        
        # Return generic JSON error for non-HTTP exceptions
        return error_response("An unexpected error occurred on the server.", 500)
        
    @app.errorhandler(404)
    def not_found(e):
        return error_response("Endpoint not found", 404)

    @app.errorhandler(405)
    def method_not_allowed(e):
        return error_response("Method not allowed", 405)
        
    @app.errorhandler(429)
    def ratelimit_handler(e):
        return error_response("Too many requests. Please try again later.", 429)
