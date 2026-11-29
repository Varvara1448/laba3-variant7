import io
from PIL import Image
import pytest
from some_app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False  # Отключаем CSRF для тестов
    with app.test_client() as client:
        yield client

def test_index_page(client):
    """Проверяем, что главная страница открывается"""
    resp = client.get('/')
    assert resp.status_code == 200
    assert 'Порядок каналов'.encode('utf-8') in resp.data

def test_health(client):
    """Проверяем health-check"""
    resp = client.get('/health')
    assert resp.status_code == 200
    assert resp.json == {'status': 'ok'}

def test_reorder_channels():
    """Проверяем саму функцию перестановки каналов"""
    from image_utils import reorder_channels
    import tempfile
    import os

    # Создаём тестовую картинку (красный квадрат 10x10)
    img = Image.new('RGB', (10, 10), (255, 0, 0))
    
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, 'test.png')
        img.save(src)
        
        # Меняем R на B (должен получиться синий)
        out = reorder_channels(src, 'BGR', tmp)
        
        assert os.path.exists(out)
        res_img = Image.open(out)
        assert res_img.getpixel((0, 0)) == (0, 0, 255)  # Синий цвет