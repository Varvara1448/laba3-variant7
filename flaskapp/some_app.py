import os
import certifi
os.environ['SSL_CERT_FILE'] = certifi.where()

from flask import Flask, render_template, url_for
from flask_wtf import FlaskForm, RecaptchaField
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length
from flask_bootstrap import Bootstrap

from image_utils import reorder_channels, save_histogram, save_mean_profiles

app = Flask(__name__)
Bootstrap(app)

# --- Конфигурация ---
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')

app.config['RECAPTCHA_PUBLIC_KEY'] = '6LdnXjguAAAAADc3ugmvqCV9_2Ri7fJ1mXH_6I93'
app.config['RECAPTCHA_PRIVATE_KEY'] = '6LdnXjguAAAAAJjKSyqCovdxuHdKgF_a2mrMWLPB'

app.config['RECAPTCHA_USE_SSL'] = False
app.config['RECAPTCHA_OPTIONS'] = {'theme': 'white'}

# Папки для загрузок и графиков
UPLOAD_FOLDER = os.path.join('static', 'uploads')
PLOTS_FOLDER = os.path.join('static', 'plots')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PLOTS_FOLDER, exist_ok=True)


# --- Форма ---
class ImageForm(FlaskForm):
    order = StringField(
        'Порядок каналов (например, BGR)',
        validators=[DataRequired(), Length(min=3, max=3)],
    )
    upload = FileField(
        'Загрузите изображение',
        validators=[
            FileRequired(),
            FileAllowed(['jpg', 'jpeg', 'png'], 'Только изображения!'),
        ],
    )
    recaptcha = RecaptchaField()
    submit = SubmitField('Обработать')


# --- Маршруты ---
@app.route('/', methods=['GET', 'POST'])
def index():
    form = ImageForm()
    if form.validate_on_submit():
        # 1. Сохраняем загруженный файл
        filename = form.upload.data.filename
        upload_path = os.path.join(UPLOAD_FOLDER, filename)
        form.upload.data.save(upload_path)

        # 2. Переставляем каналы
        order = form.order.data.upper()
        try:
            result_path = reorder_channels(upload_path, order, UPLOAD_FOLDER)
        except ValueError as e:
            return render_template('index.html', form=form, error=str(e))

        # 3. Строим графики
        hist_path = os.path.join(PLOTS_FOLDER, 'hist.png')
        vert_path = os.path.join(PLOTS_FOLDER, 'vert.png')
        horiz_path = os.path.join(PLOTS_FOLDER, 'horiz.png')
        save_histogram(upload_path, hist_path)
        save_mean_profiles(upload_path, vert_path, horiz_path)

        # 4. Показываем результат
        return render_template(
            'result.html',
            original=url_for('static', filename=f'uploads/{filename}'),
            result=url_for('static', filename=f'uploads/{os.path.basename(result_path)}'),
            hist=url_for('static', filename='plots/hist.png'),
            vert=url_for('static', filename='plots/vert.png'),
            horiz=url_for('static', filename='plots/horiz.png'),
            order=order,
        )

    return render_template('index.html', form=form)


@app.route('/health')
def health():
    """Простой health-check для Render."""
    return {'status': 'ok'}


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)