from flask import Flask, render_template, request, jsonify, redirect, url_for
import random
from models import Quote, ViewCounter, db
from forms import QuoteForm
from database import init_db

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'

# Инициализация базы данных
init_db(app)


def get_random_quote():
    """Получение случайной цитаты с учетом веса"""
    quotes = Quote.query.all()
    if not quotes:
        return None

    # Взвешенный случайный выбор
    weights = [quote.weight for quote in quotes]
    chosen_quote = random.choices(quotes, weights=weights, k=1)[0]
    return chosen_quote


@app.route('/')
def index():
    # Увеличиваем счетчик просмотров
    counter = ViewCounter.query.first()
    counter.count += 1
    db.session.commit()

    quote = get_random_quote()
    return render_template('index.html', quote=quote, view_count=counter.count)


@app.route('/add_quote', methods=['GET', 'POST'])
def add_quote():
    form = QuoteForm()

    if form.validate_on_submit():
        text = form.text.data.strip()
        source = form.source.data.strip()
        weight = form.weight.data

        # Проверка на дубликаты
        if Quote.query.filter_by(text=text).first():
            form.text.errors.append('Такая цитата уже существует!')
            return render_template('add_quote.html', form=form)

        # Проверка на максимальное количество цитат у источника
        source_quotes_count = Quote.query.filter_by(source=source).count()
        if source_quotes_count >= 3:
            form.source.errors.append('У этого источника уже максимальное количество цитат (3)')
            return render_template('add_quote.html', form=form)

        # Создание новой цитаты
        new_quote = Quote(text=text, source=source, weight=weight)
        db.session.add(new_quote)
        db.session.commit()

        return redirect(url_for('index'))

    return render_template('add_quote.html', form=form)


@app.route('/like/<int:quote_id>', methods=['POST'])
def like_quote(quote_id):
    quote = Quote.query.get_or_404(quote_id)
    quote.likes += 1
    db.session.commit()
    return jsonify({'likes': quote.likes, 'dislikes': quote.dislikes})


@app.route('/dislike/<int:quote_id>', methods=['POST'])
def dislike_quote(quote_id):
    quote = Quote.query.get_or_404(quote_id)
    quote.dislikes += 1
    db.session.commit()
    return jsonify({'likes': quote.likes, 'dislikes': quote.dislikes})


@app.route('/top_quotes')
def top_quotes():
    top_quotes = Quote.query.order_by(Quote.likes.desc()).limit(10).all()
    return render_template('top_quotes.html', quotes=top_quotes)


@app.route('/dashboard')
def dashboard():
    total_quotes = Quote.query.count()
    total_views = ViewCounter.query.first().count
    most_popular = Quote.query.order_by(Quote.likes.desc()).first()
    recent_quotes = Quote.query.order_by(Quote.created_at.desc()).limit(5).all()

    return render_template('dashboard.html',
                           total_quotes=total_quotes,
                           total_views=total_views,
                           most_popular=most_popular,
                           recent_quotes=recent_quotes)


if __name__ == '__main__':
    with app.app_context():
        # Добавляем русские цитаты при первом запуске
        if Quote.query.count() == 0:
            add_russian_quotes()
    # Замените эту строку:
    # app.run(debug=True)
    # На эту:
    app.run(host='0.0.0.0', port=5000, debug=False)