from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from database import db

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fees.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'super-secret-key-change-in-production'
    
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app, origins=["http://localhost:5500", "http://127.0.0.1:5500"])
    
    from routes import auth_routes, student_routes, payment_routes
    app.register_blueprint(auth_routes.bp)
    app.register_blueprint(student_routes.bp)
    app.register_blueprint(payment_routes.bp)
    
    with app.app_context():
        db.create_all()
        # Seed initial users if empty (optional)
        from models.student import User
        if not User.query.first():
            users = [
                # Add users from the list (system admins, finance admins, students)
                # For brevity, we'll add a few; you can expand later
                User(name='System Admin', email='systemadmin@sysadminmc.kiu.ac.ug', password='pass123', role='system', first_login=True),
                User(name='Julius Ojulong', email='julius@sysadminmc.kiu.ac.ug', password='pass123', role='system', first_login=True),
                User(name='Finance Admin', email='financeadmin@finadminmc.kiu.ac.ug', password='pass123', role='finance', first_login=True),
                User(name='Mary', email='mary@studmc.kiu.ac.ug', password='pass123', role='student', student_id='STU001', program='Health Science', first_login=True),
                # ... add all others similarly
            ]
            db.session.add_all(users)
            db.session.commit()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)