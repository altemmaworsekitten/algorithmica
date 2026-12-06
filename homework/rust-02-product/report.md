# Rust ДЗ №2 — Карточка товара

## Код `main.rs`

```rust
enum ProductStatus {
    Available,
    Reserved,
    SoldOut,
}

struct Product {
    title: String,
    price: u32,
    status: ProductStatus,
}

fn print_product(product: &Product) {
    let status = match product.status {
        ProductStatus::Available => "В наличии",
        ProductStatus::Reserved => "Отложен",
        ProductStatus::SoldOut => "Закончился",
    };

    println!("Название: {}", product.title);
    println!("Цена: {} руб.", product.price);
    println!("Статус: {status}");
}

fn main() {
    let product = Product {
        title: String::from("Тетрадь"),
        price: 80,
        status: ProductStatus::Reserved,
    };

    print_product(&product);
}
```

## Скриншот вывода

![Карточка со статусом «Отложен»](output.png)

Проверены все три статуса: «В наличии», «Отложен» и «Закончился». Название и цена во всех случаях одинаковые.
