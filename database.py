from models import db


def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()

        # Инициализация счетчика просмотров
        from models import ViewCounter
        if not ViewCounter.query.first():
            counter = ViewCounter(count=0)
            db.session.add(counter)
            db.session.commit()