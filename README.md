# Craftpainting для Android

Початкова Android-версія Craftpainting на Python + Kivy.

## Функції
- Відкриття фотографії через системний вибір файлів.
- Розмір картини від 1×1 до 64×64 блоків.
- Налаштування масштабу експорту.
- Чорно-білий режим.
- Попередній перегляд.
- Збереження PNG у папку Pictures/Craftpainting у сховищі застосунку.

## Як зібрати APK

Найпростіше збирати APK через Ubuntu 22.04/24.04 у WSL2 або на Linux-комп'ютері.

1. Встанови WSL2 та Ubuntu.
2. У терміналі Ubuntu встанови залежності:

```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip python3-venv \
    autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev \
    libtinfo6 cmake libffi-dev libssl-dev
```

3. Розпакуй цей проєкт у файлову систему Ubuntu, не в `/mnt/c`, якщо можливо.
4. Створи середовище та встанови Buildozer:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install buildozer cython==0.29.36
```

5. У папці, де лежить `buildozer.spec`, виконай:

```bash
buildozer android debug
```

Перший запуск завантажить Android SDK/NDK та може тривати довго.
Готовий APK буде у папці `bin/`.

## Встановлення на телефон

Скопіюй APK на Android-пристрій, відкрий його та дозволь встановлення застосунку з цього джерела, якщо Android попросить.

## Примітки
- Це вихідний проєкт, а не вже скомпільований APK.
- Для збірки потрібні Linux/WSL2, Android SDK/NDK та інтернет під час першої збірки.
- Поточна версія — базовий піксельний алгоритм; вона ще не відтворює точну палітру чи алгоритм оригінального Craftpainting.
