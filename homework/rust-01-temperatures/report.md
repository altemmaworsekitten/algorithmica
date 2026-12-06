# Rust ДЗ №1 — Температуры

## Код `main.rs`

```rust
fn min_max(values: &[i32; 5]) -> (i32, i32) {
    let mut minimum = values[0];
    let mut maximum = values[0];

    for &value in &values[1..] {
        minimum = minimum.min(value);
        maximum = maximum.max(value);
    }

    (minimum, maximum)
}

fn main() {
    let temperatures: [i32; 5] = [4, -3, 0, 7, -3];
    let (minimum, maximum) = min_max(&temperatures);

    println!("Минимальная температура: {minimum}");
    println!("Максимальная температура: {maximum}");
}
```

## Скриншот вывода

![Вывод программы для исходного массива](output.png)

Для массива `[-8, -2, -7, -4, -6]` программа также проверена: минимум **−8**, максимум **−2**.
