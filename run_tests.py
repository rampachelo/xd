import subprocess
import sys
import os
import importlib.util

def check_and_install_dependencies():
    """Проверяет и устанавливает необходимые зависимости"""
    dependencies = ['pytest', 'coverage', 'radon', 'flake8', 'black']
    missing = []
    
    for dep in dependencies:
        if importlib.util.find_spec(dep) is None:
            missing.append(dep)
    
    if missing:
        print(f"Установка отсутствующих зависимостей: {missing}")
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing)

def run_tests_with_coverage():
    """Запускает тесты с покрытием"""
    print("=" * 60)
    print("ЗАПУСК ТЕСТОВ С ПОКРЫТИЕМ")
    print("=" * 60)
    
    # Создаем папку для отчетов, если её нет
    if not os.path.exists('coverage_report'):
        os.makedirs('coverage_report')
    
    result = subprocess.run([
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "--cov=app",
        "--cov-report=term",
        "--cov-report=html:coverage_report",
        "--cov-report=xml:coverage.xml"
    ])
    
    return result.returncode == 0

def analyze_code_metrics():
    """Анализирует метрики кода"""
    print("\n" + "=" * 60)
    print("МЕТРИКИ КОДА")
    print("=" * 60)
    
    # Проверяем существование файлов
    if not os.path.exists('app.py'):
        print("❌ Файл app.py не найден!")
        return None
    
    try:
        from radon.complexity import cc_visit
        from radon.metrics import h_visit
        from radon.raw import analyze
    except ImportError:
        print("❌ Модуль radon не установлен. Установите: pip install radon")
        return None
    
    with open('app.py', 'r', encoding='utf-8') as f:
        code = f.read()
    
    # Анализ строк кода
    raw_metrics = analyze(code)
    print(f"\n📊 Статистика кода (app.py):")
    print(f"   LOC (всего строк): {raw_metrics.loc}")
    print(f"   SLOC (строк кода): {raw_metrics.sloc}")
    print(f"   Комментарии: {raw_metrics.comments}")
    print(f"   Пустые строки: {raw_metrics.blank}")
    
    # Цикломатическая сложность
    print(f"\n🔄 Цикломатическая сложность:")
    try:
        complexity_results = cc_visit(code)
        
        total_complexity = 0
        complex_functions = []
        
        for func in complexity_results:
            total_complexity += func.complexity
            if func.complexity > 5:
                complex_functions.append((func.name, func.complexity))
            
            print(f"   {func.name}: {func.complexity}")
        
        avg_complexity = total_complexity / len(complexity_results) if complexity_results else 0
        print(f"\n   Средняя сложность: {avg_complexity:.2f}")
        print(f"   Всего функций: {len(complexity_results)}")
        
        if complex_functions:
            print(f"\n⚠️  Функции с высокой сложностью (>5):")
            for name, complexity in complex_functions:
                print(f"   - {name}: {complexity}")
        
        # Метрики Холстеда
        try:
            h_metrics = h_visit(code)
            print(f"\n📐 Метрики Холстеда:")
            print(f"   Словарь: {h_metrics.total.vocabulary}")
            print(f"   Длина: {h_metrics.total.length}")
            print(f"   Объем: {h_metrics.total.volume:.2f}")
            print(f"   Сложность: {h_metrics.total.difficulty:.2f}")
            print(f"   Усилие: {h_metrics.total.effort:.2f}")
        except Exception as e:
            print(f"   Не удалось рассчитать метрики Холстеда: {e}")
        
        return {
            'loc': raw_metrics.loc,
            'sloc': raw_metrics.sloc,
            'comments': raw_metrics.comments,
            'blank': raw_metrics.blank,
            'avg_complexity': avg_complexity,
            'total_functions': len(complexity_results),
            'complex_functions': complex_functions
        }
    except Exception as e:
        print(f"❌ Ошибка при анализе сложности: {e}")
        return None

def check_code_style():
    """Проверяет стиль кода"""
    print("\n" + "=" * 60)
    print("ПРОВЕРКА СТИЛЯ КОДА")
    print("=" * 60)
    
    if not os.path.exists('app.py'):
        print("❌ Файл app.py не найден!")
        return
    
    # Flake8
    try:
        result = subprocess.run(["flake8", "app.py", "--max-complexity=10"], 
                              capture_output=True, text=True)
        
        if result.stdout:
            print("\n🔍 Проблемы стиля (flake8):")
            print(result.stdout)
        else:
            print("\n✅ Стиль кода соответствует требованиям (flake8)!")
    except FileNotFoundError:
        print("\n⚠️  flake8 не установлен")
    
    # Black (проверка форматирования)
    try:
        result = subprocess.run(["black", "--check", "app.py"], 
                              capture_output=True, text=True)
        
        if result.returncode != 0:
            print("\n⚠️  Код требует форматирования black")
            print("   Запустите: black app.py")
        else:
            print("✅ Код отформатирован правильно (black)")
    except FileNotFoundError:
        print("\n⚠️  black не установлен")

def generate_report(metrics):
    """Генерирует отчет"""
    print("\n" + "=" * 60)
    print("ИТОГОВЫЙ ОТЧЕТ")
    print("=" * 60)
    
    from datetime import datetime
    
    if metrics:
        report = f"""
ОТЧЕТ О ТЕСТИРОВАНИИ И МЕТРИКАХ
Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 МЕТРИКИ КОДА:
• Всего строк кода (LOC): {metrics['loc']}
• Строк кода без комментариев (SLOC): {metrics['sloc']}
• Комментарии: {metrics['comments']}
• Пустые строки: {metrics['blank']}
• Всего функций: {metrics['total_functions']}
• Средняя цикломатическая сложность: {metrics['avg_complexity']:.2f}

"""
        if metrics['complex_functions']:
            report += "⚠️  ФУНКЦИИ С ВЫСОКОЙ СЛОЖНОСТЬЮ:\n"
            for name, complexity in metrics['complex_functions']:
                report += f"   • {name}: {complexity}\n"
        else:
            report += "✅ Все функции имеют приемлемую сложность\n"
    else:
        report = "❌ Не удалось рассчитать метрики\n"
    
    print(report)
    
    # Сохраняем отчет
    with open('test_report.txt', 'w', encoding='utf-8') as f:
        f.write(report)
    
    print("\n✅ Отчет сохранен в test_report.txt")
    if os.path.exists('coverage_report/index.html'):
        print("📊 Отчет о покрытии: coverage_report/index.html")

def main():
    """Главная функция"""
    print("🔬 АНАЛИЗ ПРОЕКТА БИБЛИОТЕКИ")
    print("=" * 60)
    
    # Проверяем наличие папки tests
    if not os.path.exists('tests'):
        print("❌ Папка tests не найдена!")
        print("   Создайте папку tests и добавьте тестовые файлы")
        return
    
    # Проверяем и устанавливаем зависимости
    try:
        check_and_install_dependencies()
    except Exception as e:
        print(f"⚠️  Ошибка при установке зависимостей: {e}")
    
    # Запускаем тесты
    tests_passed = run_tests_with_coverage()
    
    if tests_passed:
        print("\n✅ Все тесты пройдены успешно!")
    else:
        print("\n❌ Некоторые тесты не пройдены!")
    
    # Анализируем метрики
    metrics = analyze_code_metrics()
    
    # Проверяем стиль
    check_code_style()
    
    # Генерируем отчет
    generate_report(metrics)
    
    print("\n" + "=" * 60)
    print("ГОТОВО!")
    print("=" * 60)

if __name__ == '__main__':
    main()