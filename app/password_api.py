# from flask import Flask, request, jsonify
# from hashlib import sha256
# import re
# from flask_cors import CORS

# app = Flask(__name__)
# CORS(app)

# # In-memory store for demonstration (replace with a database like MongoDB/Postgres in production)
# password_hashes_by_user = {}

# # --- Helper Functions ---

# def hash_password(password: str) -> str:
#     """Returns SHA-256 hash of the password"""
#     return sha256(password.encode()).hexdigest()

# def is_weak_password(password: str) -> bool:
#     """Checks password strength. Adjust pattern as needed."""
#     return len(password) < 8 or not re.search(r"[A-Z]", password) or not re.search(r"[0-9]", password)

# # --- API Endpoint ---

# @app.route('/check-password', methods=['POST'])
# def check_password():
#     data = request.json
#     user_id = data.get('user_id')  # Unique identifier per browser/session
#     password = data.get('password')

#     if not user_id or not password:
#         return jsonify({'error': 'Missing user_id or password'}), 400

#     pw_hash = hash_password(password)
#     reused = pw_hash in password_hashes_by_user.get(user_id, [])

#     weak = is_weak_password(password)

#     # Save if not reused
#     if not reused:
#         password_hashes_by_user.setdefault(user_id, []).append(pw_hash)

#     return jsonify({
#         'reused': reused,
#         'weak': weak,
#         'message': (
#             "Password reused!" if reused else
#             "Weak password!" if weak else
#             "Password accepted."
#         )
#     }), 200

# # --- Run Server ---

# if __name__ == '__main__':
#     app.run(debug=True, port=5005)
