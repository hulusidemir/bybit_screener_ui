# Bybit Market Scanner

This Streamlit application scans all USDT perpetual futures markets on the Bybit exchange. It applies a series of technical indicators to each market and generates a bullish or bearish "sentiment score" to identify potential trading signals across the entire exchange.

## Kurulum (Setup)

Projeyi çalıştırmak için aşağıdaki adımları izleyin. Bu komutların bir terminal veya komut istemcisinde çalıştırılması gerekmektedir.

### 1. Python Virtual Environment Oluşturma

Proje bağımlılıklarını sisteminizdeki diğer Python projelerinden izole etmek için bir sanal ortam oluşturmak en iyi pratiktir.

```bash
# Proje klasörüne gidin
cd bybit_scanner

# 'venv' adında bir sanal ortam oluşturun
python3 -m venv venv
```

### 2. Sanal Ortamı Aktive Etme

Oluşturduğunuz sanal ortamı aktive etmeniz gerekir.

**Linux/macOS için:**
```bash
source venv/bin/activate
```

**Windows için:**
```bash
.\venv\Scripts\activate
```

### 3. Gerekli Kütüphaneleri Yükleme

Projenin ihtiyaç duyduğu tüm kütüphaneleri `requirements.txt` dosyasını kullanarak yükleyin.

```bash
pip install -r requirements.txt
```

## Uygulamayı Çalıştırma

Gerekli tüm kütüphaneler yüklendikten sonra, aşağıdaki komutla Streamlit uygulamasını başlatabilirsiniz:

```bash
streamlit run main.py
```

Bu komutu çalıştırdıktan sonra, web tarayıcınızda otomatik olarak yeni bir sekme açılacak ve uygulama arayüzü yüklenecektir. Tarayıcıda `http://localhost:8501` adresine giderek de uygulamaya erişebilirsiniz.

```