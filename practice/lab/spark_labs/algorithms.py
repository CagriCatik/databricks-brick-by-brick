def two_sum_sorted(numbers, target):
    """Return one value pair or None; input must be sorted."""
    i, j = 0, len(numbers) - 1
    while i < j:
        total = numbers[i] + numbers[j]
        if total == target:
            return numbers[i], numbers[j]
        if total < target:
            i += 1
        else:
            j -= 1
    return None
