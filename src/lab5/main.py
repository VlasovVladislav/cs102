import re


class Order:
    """Представляет заказ и содержит методы форматирования его данных."""

    def __init__(self, order_id: str, products: str, customer_name: str,
                 address: str, phone: str, priority: str):
        """Инициализирует объект заказа с переданными данными."""
        self.order_id = order_id
        self.products = products
        self.customer_name = customer_name
        self.address = address
        self.phone = phone
        self.priority = priority
        self.country = address.split('. ')[0]

    def format_products(self):
        """Объединяет одинаковые продукты и указывает их количество."""
        current_products = self.products.split(', ')
        formated_products = dict()
        for product in current_products:
            if product not in formated_products:
                formated_products[product] = 1
            else:
                formated_products[product] += 1
        formated_string = []
        for curr_prod, count in formated_products.items():
            if count != 1:
                form = f'{curr_prod} x{count}'
            else:
                form = f'{curr_prod}'
            formated_string.append(form)
        return ', '.join(formated_string)

    def format_address(self):
        """Удаляет страну из адреса и возвращает оставшиеся компоненты."""
        wr_adr = self.address
        wr_adr = wr_adr.split('. ')
        right_address = wr_adr[1:]
        return '. '.join(right_address)


class Order_Validator:
    """Проверяет корректность адреса и номера телефона заказа."""

    def __init__(self, order):
        """Принимает объект заказа для последующей проверки."""
        self.order = order

    def validate_phone(self):
        """Проверяет соответствие номера телефона заданному формату."""
        phone = self.order.phone
        phone_pattern = r'^\+\d-\d{3}-\d{3}-\d{2}-\d{2}$'
        if not (re.fullmatch(phone_pattern, phone)):
            return False
        return True

    def validate_address(self):
        """Проверяет наличие четырёх компонентов в адресе."""
        address = self.order.address
        if len(address.split('. ')) != 4:
            return False
        return True

    def validate_order(self):
        """Возвращает список кодов ошибок, обнаруженных в заказе."""
        errors = []
        if not (self.validate_address()):
            errors.append(1)
        if not (self.validate_phone()):
            errors.append(2)
        return errors


class OrderFactory:
    """Создаёт объекты Order из исходных строк заказов."""

    def __init__(self, dirty_order: str):
        """Сохраняет исходную строку заказа."""
        self.dirty_order = dirty_order

    def string_split(self):
        """Разделяет строку заказа на отдельные поля."""
        clear_string = self.dirty_order.split(';')
        return clear_string

    def create_order(self):
        """Создаёт и возвращает объект Order."""
        order_id, products, customer_name, address, phone, priority = self.string_split()
        return Order(order_id, products, customer_name, address, phone, priority)


class OrderReader:
    """Отвечает за чтение данных из файла с заказами."""

    def __init__(self, filename):
        """Инициализирует объект и сохраняет имя файла."""
        self.filename = filename
        self.file = None

    def open_file(self):
        """Открывает файл для чтения в кодировке UTF-8."""
        self.file = open(self.filename, encoding='utf-8')
        return self.file

    def read_orders(self):
        """Считывает заказы из файла и возвращает список строк."""
        orders = []
        for order in self.open_file().readlines():
            orders.append(order.strip())
        self.close_file()
        return orders

    def close_file(self):
        """Закрывает открытый файл."""
        self.file.close()


class OrderCollection:
    """Управляет обработкой, проверкой и сортировкой заказов."""

    def __init__(self, dirt_orders):
        """Инициализирует списки исходных, валидных и невалидных заказов."""
        self.dirt_orders = dirt_orders
        self.form_orders = []
        self.valid_orders = []
        self.invalid_orders = []

    def create_orders(self):
        """Преобразует исходные строки в объекты Order."""
        for order in self.dirt_orders:
            self.form_orders.append(OrderFactory(order).create_order())

    def validate_orders(self):
        """Проверяет заказы и распределяет их по двум спискам."""
        for order in self.form_orders:
            errors = Order_Validator(order).validate_order()
            if len(errors) != 0:
                self.invalid_orders.append((order, errors))
            else:
                self.valid_orders.append(order)

    def sort_orders(self):
        """Сортирует валидные заказы по стране и приоритету."""
        priorities = {'MAX': 1, 'MIDDLE': 2, 'LOW': 3}
        self.valid_orders = sorted(
            self.valid_orders,
            key=lambda order: (
                0 if order.country == 'Россия' else 1,
                order.country,
                priorities[order.priority]
            )
        )

    def save_orders(self):
        """Передаёт валидные и невалидные заказы для записи в файлы."""
        writer = OrderWriter(self.valid_orders, self.invalid_orders)
        writer.write_invalid_orders()
        writer.write_valid_orders()

    def read_orders(self):
        """Считывает исходные заказы из файла orders.txt."""
        reader = OrderReader('orders.txt')
        self.dirt_orders = reader.read_orders()

    def process_orders(self):
        """Выполняет полный цикл обработки заказов."""
        self.read_orders()
        self.create_orders()
        self.validate_orders()
        self.sort_orders()
        self.save_orders()


class OrderWriter:
    """Записывает результаты обработки заказов в файлы."""

    def __init__(self, valid_orders, invalid_orders):
        """Принимает списки валидных и невалидных заказов."""
        self.valid_orders = valid_orders
        self.invalid_orders = invalid_orders

    def write_valid_orders(self):
        """Записывает отформатированные валидные заказы в файл."""
        f = open('order_country.txt', mode='w')
        for order in self.valid_orders:
            order_id = order.order_id
            products = order.format_products()
            name = order.customer_name
            address = order.format_address()
            phone = order.phone
            priority = order.priority
            good_order = f'{order_id};{products};{name};{address};{phone};{priority}'
            f.write(good_order + '\n')
        f.close()

    def write_invalid_orders(self):
        """Записывает невалидные заказы и сведения об обнаруженных ошибках."""
        f = open('non_valid_orders.txt', mode='w')
        for i in self.invalid_orders:
            order, errors = i
            order_id = order.order_id
            for error in errors:
                if error == 1:
                    if len(order.address) != 0:
                        f.write(f'{order_id};{error};{order.address}\n')
                    else:
                        f.write(f'{order_id};{error};no data\n')

                else:
                    if len(order.phone) != 0:
                        f.write(f'{order_id};{error};{order.phone}\n')
                    else:
                        f.write(f'{order_id};{error};no data\n')
        f.close()


if __name__ == '__main__':
    """Запускает полный цикл обработки заказов при запуске файла."""
    collection = OrderCollection([])
    collection.process_orders()