import re

class Order:
    def __init__(self,order_id:str, products:str, customer_name:str, address:str, phone:str, priority:str):
        self.order_id = order_id
        self.products = products
        self.customer_name = customer_name
        self.address = address
        self.phone = phone
        self.priority = priority
        self.country = address.split('. ')[0]
    def format_products(self):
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
        wr_adr = self.address
        wr_adr = wr_adr.split('. ')
        right_address = wr_adr[1:]
        return '. '.join(right_address)


class Order_Validator:
    def __init__(self,order):
        self.order = order

    def validate_phone(self):
        phone = self.order.phone
        phone_pattern = r'^\+\d-\d{3}-\d{3}-\d{2}-\d{2}$'
        if not(re.fullmatch(phone_pattern,phone)):
            return False
        return True

    def validate_address(self):
        address = self.order.address
        if len(address.split('. ')) != 4:
            return False
        return True

    def validate_order(self):
        errors = []
        if not(self.validate_phone()):
            errors.append(2)
        if not(self.validate_address()):
            errors.append(1)
        return errors

class OrderFactory:
    def __init__(self, dirty_order:str):
        self.dirty_order = dirty_order

    def string_split(self):
        clear_string = self.dirty_order.split(';')
        return clear_string

    def create_order(self):
        order_id, products, customer_name, address, phone, priority = self.string_split()
        return Order(order_id, products, customer_name, address, phone, priority)

class OrderReader:
    def __init__(self,filename):
        self.filename = filename
        self.file = None

    def open_file(self):
        self.file = open(self.filename, encoding='utf-8')
        return self.file

    def read_orders(self):
        orders = []
        for order in self.open_file().readlines():
            orders.append(order.strip())
        self.close_file()
        return orders

    def close_file(self):
        self.file.close()

class OrderCollection:
    def __init__(self,dirt_orders):
        self.dirt_orders = dirt_orders
        self.form_orders = []
        self.valid_orders = []
        self.invalid_orders = []
    def create_orders(self):
        for order in self.dirt_orders:
            self.form_orders.append(OrderFactory(order).create_order())

    def validate_orders(self):
        for order in self.form_orders:
            errors = Order_Validator(order).validate_order()
            if len(errors) != 0:
                self.invalid_orders.append((order,errors))
            else:
                self.valid_orders.append(order)

    def sort_orders(self):
        priorities = {'MAX': 1,'MIDDLE': 2,'LOW': 3}
        self.valid_orders = sorted(self.valid_orders,key=lambda order: (0 if order.country == 'Российская Федерация' else 1, order.country, priorities[order.priority]))

    def save_orders(self):
        writer = OrderWriter(self.valid_orders,self.invalid_orders)
        writer.write_invalid_orders()
        writer.write_valid_orders()

    def read_orders(self):
        reader = OrderReader('orders.txt')
        self.dirt_orders = reader.read_orders()

    def process_orders(self):
        self.read_orders()
        self.create_orders()
        self.validate_orders()
        self.sort_orders()
        self.save_orders()



class OrderWriter:
    def __init__(self, valid_orders, invalid_orders):
        self.valid_orders = valid_orders
        self.invalid_orders = invalid_orders

    def write_valid_orders(self):
        f = open('order_country.txt',mode='w')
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
        f = open('non_valid_orders.txt',mode='w')
        for i in self.invalid_orders:
            order,errors = i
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

collection = OrderCollection([])
collection.process_orders()