from flask import request, jsonify
from models import db, Admin, Opportunity
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from itsdangerous import URLSafeTimedSerializer
from flask import current_app

def register_routes(app, login_manager):

    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))

    @app.route('/api/signup', methods=['POST'])
    def signup():
        data = request.get_json()
        full_name = data.get('full_name')
        email = data.get('email')
        password = data.get('password')
        confirm = data.get('confirm_password')

        if not all([full_name, email, password, confirm]):
            return jsonify({'error': 'All fields required'}), 400

        if password != confirm:
            return jsonify({'error': 'Passwords do not match'}), 400

        if len(password) < 8:
            return jsonify({'error': 'Password must be 8 characters'}), 400

        if Admin.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already exists'}), 400

        hashed = generate_password_hash(password)
        user = Admin(full_name=full_name, email=email, password_hash=hashed)
        db.session.add(user)
        db.session.commit()

        return jsonify({'message': 'Signup successful'}), 201

    @app.route('/api/login', methods=['POST'])
    def login():
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        remember = data.get('remember', False)

        user = Admin.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({'error': 'Invalid email or password'}), 401

        login_user(user, remember=remember)
        return jsonify({'message': 'Login successful'}), 200

    @app.route('/api/logout')
    @login_required
    def logout():
        logout_user()
        return jsonify({'message': 'Logged out'})

    @app.route('/api/forgot-password', methods=['POST'])
    def forgot_password():
        data = request.get_json()
        email = data.get('email')

        user = Admin.query.filter_by(email=email).first()

        if user:
            s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
            token = s.dumps(email, salt='reset-password')
            print(f"RESET LINK: http://localhost:5000/reset/{token}")

        return jsonify({'message': 'If email exists, reset link sent'}), 200

    @app.route('/api/opportunities', methods=['GET'])
    @login_required
    def get_ops():
        ops = Opportunity.query.filter_by(admin_id=current_user.id).all()
        return jsonify([{
            'id': op.id,
            'name': op.name,
            'category': op.category,
            'duration': op.duration,
            'start_date': op.start_date,
            'description': op.description,
            'skills': op.skills,
            'future_opportunities': op.future_opportunities,
            'max_applicants': op.max_applicants
        } for op in ops])

    @app.route('/api/opportunities', methods=['POST'])
    @login_required
    def create_op():
        data = request.get_json()

        op = Opportunity(
            name=data['name'],
            duration=data['duration'],
            start_date=data['start_date'],
            description=data['description'],
            skills=data['skills'],
            category=data['category'],
            future_opportunities=data['future_opportunities'],
            max_applicants=data.get('max_applicants'),
            admin_id=current_user.id
        )

        db.session.add(op)
        db.session.commit()
        return jsonify({'message': 'Created successfully'}), 201

    @app.route('/api/opportunities/<int:id>', methods=['DELETE'])
    @login_required
    def delete_op(id):
        op = Opportunity.query.get_or_404(id)

        if op.admin_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403

        db.session.delete(op)
        db.session.commit()
        return jsonify({'message': 'Deleted successfully'})

    @app.route('/api/opportunities/<int:id>', methods=['GET'])
    @login_required
    def get_op(id):
        op = Opportunity.query.get_or_404(id)
        if op.admin_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        return jsonify({
            'id': op.id,
            'name': op.name,
            'category': op.category,
            'duration': op.duration,
            'start_date': op.start_date,
            'description': op.description,
            'skills': op.skills,
            'future_opportunities': op.future_opportunities,
            'max_applicants': op.max_applicants
        })

    @app.route('/api/opportunities/<int:id>', methods=['PUT'])
    @login_required
    def update_op(id):
        op = Opportunity.query.get_or_404(id)
        if op.admin_id != current_user.id:
            return jsonify({'error': 'Unauthorized'}), 403
            
        data = request.get_json()
        op.name = data['name']
        op.duration = data['duration']
        op.start_date = data['start_date']
        op.description = data['description']
        op.skills = data['skills']
        op.category = data['category']
        op.future_opportunities = data['future_opportunities']
        op.max_applicants = data.get('max_applicants')
        
        db.session.commit()
        return jsonify({'message': 'Updated successfully'})
