# -*- coding: utf-8 -*-
"""
ДЗ: Наследование и синглтон.
Базовый класс с абстрактными методами (получение данных с сайта,
преобразование данных в словарь) и класс-наследник для работы с DummyJSON.
Наследник сделан синглтоном: сколько бы раз его ни создавали,
объект всегда один и тот же.
"""

import requests
from abc import ABC, abstractmethod


class Model(ABC):
    """Базовый класс модели данных.

    Содержит два абстрактных метода, которые обязаны реализовать наследники:
    - download(): получение информации с веб-сайта по массиву категорий;
    - to_dict(): преобразование полученных данных в словарь.
    """

    url = "https://dummyjson.com/products"

    @abstractmethod
    def download(self, categories):
        # Получение информации с веб-сайта.
        # Метод принимает массив категорий, по которым нужно загрузить данные.
        pass

    @abstractmethod
    def to_dict(self, data):
        # Преобразование данных с сайта в словарь.
        pass


class Loader(Model):
    """Класс-наследник для работы с DummyJSON.

    Реализует оба абстрактных метода базового класса.
    Сделан синглтоном через __new__: при повторном создании
    возвращается один и тот же объект.
    """

    _instance = None  # единственный экземпляр класса

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        # __init__ вызывается при каждом обращении к Loader(),
        # поэтому защита от повторной инициализации обязательна.
        if not getattr(self, "_initialized", False):
            self._initialized = True

    def download(self, categories):
        """Получение данных с сайта DummyJSON по указанным категориям.

        Для каждой категории отправляется GET-запрос вида
        https://dummyjson.com/products/category/<категория>.
        Возвращает общий список товаров по всем категориям.
        """
        all_products = []
        for category in categories:
            response = requests.get(f"{self.url}/category/{category}", timeout=10)
            response.raise_for_status()  # ошибка HTTP прервёт выполнение
            all_products.extend(response.json()["products"])
        return all_products

    def to_dict(self, data):
        """Преобразование данных с сайта в словарь.

        Ключ словаря — идентификатор товара, значение — сам товар.
        Так по id можно быстро находить нужный продукт.
        """
        return {product["id"]: product for product in data}


if __name__ == "__main__":
    loader = Loader()

    # Загружаем данные по указанным категориям
    data = loader.download(["beauty", "smartphones"])

    # Преобразуем в словарь
    products_dict = loader.to_dict(data)

    print(f"Загружено товаров: {len(data)}")
    print(f"Товаров в словаре: {len(products_dict)}")
    print("Пример записи словаря:")
    first_id = next(iter(products_dict))
    print(products_dict[first_id]["title"], "-", products_dict[first_id]["price"], "USD")

    # Проверка синглтона: второй объект совпадает с первым
    same_loader = Loader()
    print(f"Синглтон работает: {loader is same_loader}")

    # Сохраняем результат в JSON-файл для наглядности
    import json
    with open("products.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("Результат сохранён в products.json")
