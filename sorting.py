"""Three ascending sorts that return a new list."""


def bubble_sort(items):
    result = list(items)
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for index in range(end):
            if result[index + 1] < result[index]:
                result[index], result[index + 1] = result[index + 1], result[index]
                swapped = True
        if not swapped:
            break
    return result


def selection_sort(items):
    result = list(items)
    for start in range(len(result) - 1):
        minimum = start
        for index in range(start + 1, len(result)):
            if result[index] < result[minimum]:
                minimum = index
        if minimum != start:
            result[start], result[minimum] = result[minimum], result[start]
    return result


def insertion_sort(items):
    result = list(items)
    for index in range(1, len(result)):
        value = result[index]
        position = index
        while position > 0 and value < result[position - 1]:
            result[position] = result[position - 1]
            position -= 1
        result[position] = value
    return result
