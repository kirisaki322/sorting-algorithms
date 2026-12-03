"""Measure all three sorts on the same inputs and generate the report."""

import csv
from pathlib import Path
from random import Random
from statistics import median
from timeit import Timer

from sorting import bubble_sort, insertion_sort, selection_sort


ROOT = Path(__file__).resolve().parent
SIZES = (10, 50, 100, 250, 500, 1000, 2000)
ALGORITHMS = (bubble_sort, selection_sort, insertion_sort)
LABELS = ('Пузырьком', 'Выбором', 'Вставками')
REPEATS = 7


def measure():
    random = Random(42)
    for size in SIZES:
        data = [random.randint(-10_000, 10_000) for _ in range(size)]
        expected = sorted(data)
        if any(algorithm(data) != expected for algorithm in ALGORITHMS):
            raise RuntimeError(f'Sorting verification failed for size {size}')
        calls = max(1, 125_000 // (size * size))
        timers = [Timer(lambda algorithm=algorithm: algorithm(data)) for algorithm in ALGORITHMS]
        samples = [[] for _ in timers]
        for repeat in range(REPEATS):
            for offset in range(len(timers)):
                index = (repeat + offset) % len(timers)
                samples[index].append(timers[index].timeit(calls) * 1_000 / calls)
        yield (size, calls, *(median(series) for series in samples))


def save_chart(rows):
    import matplotlib

    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator, ScalarFormatter

    sizes, _, *timings = zip(*rows)
    figure, axis = plt.subplots(figsize=(8, 4.8), layout='constrained')
    figure.patch.set_facecolor('#f4f7fc')
    for values, label, color, marker in zip(timings, LABELS, ('#2458a6', '#a34b1b', '#14756a'), ('o', 's', '^')):
        axis.plot(sizes, values, label=label, color=color, marker=marker, linewidth=2)
    axis.set(title='Сравнение трёх сортировок на случайных списках', xscale='log', yscale='log',
             xlabel='Размер списка, элементов', ylabel='Медианное время сортировки, мс')
    axis.xaxis.set_major_locator(FixedLocator(sizes))
    axis.xaxis.set_major_formatter(ScalarFormatter())
    axis.grid(alpha=0.25)
    axis.legend(loc='upper left', frameon=False)
    figure.savefig(ROOT / 'benchmark.png', dpi=180)
    plt.close(figure)


def save_results(rows):
    with (ROOT / 'benchmark.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('size', 'calls_per_repeat', 'bubble_ms', 'selection_ms', 'insertion_ms'))
        writer.writerows(rows)

    size, _, *times = rows[-1]
    ranking = sorted(zip(times, LABELS))
    lines = [
        '# Результаты замеров', '',
        'Для каждого размера создан один список случайных целых чисел с фиксированным начальным значением генератора 42. Все алгоритмы получили одинаковые данные. Время подготовки списка и проверки результата исключено из замеров. Создание копии входит во время работы каждой функции.', '',
        'В таблице приведена медиана времени одного вызова по семи сериям `timeit`. Порядок запуска алгоритмов менялся между сериями.', '',
        '| Элементы | Вызовов в серии | Пузырьком, мс | Выбором, мс | Вставками, мс |',
        '|---:|---:|---:|---:|---:|',
        *(f'| {n} | {calls} | {bubble:.4f} | {selection:.4f} | {insertion:.4f} |' for n, calls, bubble, selection, insertion in rows), '',
        '![График сравнения времени трёх сортировок](benchmark.png)', '',
        'Обе оси логарифмические. Время на случайных списках растёт примерно квадратично для каждой из трёх реализаций.', '',
        f'При {size} элементах порядок от самой быстрой сортировки к самой медленной — ' + ', '.join(f'{label.lower()} ({value:.2f} мс)' for value, label in ranking) + '.', '',
        'На почти отсортированных данных результат сравнения может измениться. Пузырьковая сортировка останавливается после прохода без обменов, а вставкам нужно меньше сдвигов. Сортировка выбором всё равно ищет минимум во всей оставшейся части списка.', '',
    ]
    (ROOT / 'results.md').write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    rows = list(measure())
    save_chart(rows)
    save_results(rows)
