# StudyBuddy Agent

Java ve Python ile geliştirilmiş yerel bir çalışma asistanı.

## Özellikler
- Ollama ile yerel model; hesaplama, saat ve not araçları.
- Java Swing arayüzü, Python ajanı ve birim testleri.

## Kurulum
Python 3, JDK 11+ ve Ollama gerekir. Ollama'yı başlatın.
Modeli indirin: `ollama pull llama3.2`
Proje klasöründe: `javac StudyBuddy.java` ve `java StudyBuddy`
Test: `py -m unittest -v` (Windows) veya `python3 -m unittest -v`.

Her soru ayrı çalışır; notlar yerel dosyada saklanır.
