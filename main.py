from collections import UserDict
from validation import validate_phone
from datetime import datetime, timedelta
BIRTHDAY_FORMAT = "%d.%m.%Y"

def input_error(func):
    """Decorator for handling input errors."""
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"ValueError: {e}"
        except KeyError as e:
            return f"KeyError: {e}"
        except IndexError:
            return "Error: Not enough arguments provided."
    return inner

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    def __init__(self, value):
        super().__init__(value)
		
class Phone(Field):
    def __init__(self, value):
        validate_phone(value)
        super().__init__(value)

class Birthday(Field):
    def __init__(self, value):
        try:
            datetime_obj = datetime.strptime(value, BIRTHDAY_FORMAT)
            super().__init__(datetime_obj)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        
        
class Record:
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones = []
        self.birthday = None
    
    def add_phone(self, phone: str):
        validate_phone(phone)
        if any(p.value == phone for p in self.phones):
            raise ValueError("This phone number already exists.")
        self.phones.append(Phone(phone))

    def edit_phone(self, phone_to_edit:str, new_phone:str) -> None:
        validate_phone(phone_to_edit)
        validate_phone(new_phone)
        for i, p in enumerate(self.phones):
            if p.value == phone_to_edit:
                self.phones[i] = Phone(new_phone)
                return
        raise ValueError(f"Phone number '{phone_to_edit}' not found.")

    def find_phone(self, phone_to_find:str) -> str | None:
        for p in self.phones:
            if p.value == phone_to_find:
                return p.value
        return None
    
    def add_birthday(self, birthday_str: str) -> None:
        self.birthday = Birthday(birthday_str)

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"

class AddressBook(UserDict):
    def add_record(self, record: 'Record'):
        self.data[record.name.value] = record

    def find(self, name:str) ->"Record | None":
        return self.data.get(name)
    
    def delete(self, name: str) -> None:
        if name in self.data:
            del self.data[name]
    
    def get_upcoming_birthdays(self):
        """Повертає список користувачів, яких потрібно привітати на наступному тижні."""
        from datetime import timedelta
        users_to_celebrate = []
        date_today = datetime.now().date()
        
        for name, record in self.data.items():
            if record.birthday is None:
                continue
                
            user_birthday = record.birthday.value.date()
            user_birthday_this_year = user_birthday.replace(year=date_today.year)
        
            if user_birthday_this_year < date_today:
                user_birthday_this_year = user_birthday.replace(year=date_today.year + 1)

            days_until_birthday = (user_birthday_this_year - date_today).days
            
            if 0 <= days_until_birthday <= 7:
                congratulation_date = user_birthday_this_year
                weekday = user_birthday_this_year.weekday()
                
                if weekday == 5:  # Saturday
                    congratulation_date = user_birthday_this_year + timedelta(days=2)
                elif weekday == 6:  # Sunday
                    congratulation_date = user_birthday_this_year + timedelta(days=1)
                
                users_to_celebrate.append({
                    "name": name,
                    "congratulation_date": congratulation_date.strftime(BIRTHDAY_FORMAT)
                })
        return users_to_celebrate


@input_error
def add_contact(args, book):
    """Додає або оновлює контакт. Формат: name phone"""
    if len(args) < 1:
        return "Error: Please provide at least a name."
    
    name = args[0]
    phone = args[1] if len(args) > 1 else None
    
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    
    if phone:
        record.add_phone(phone)
    
    return message


@input_error
def change_phone(args, book):
    """Змінює номер телефону контакту. Формат: name old_phone new_phone"""
    if len(args) < 3:
        return "Error: Please provide name, old phone, and new phone."
    
    name = args[0]
    old_phone = args[1]
    new_phone = args[2]
    
    record = book.find(name)
    if record is None:
        return f"Contact '{name}' not found."
    
    record.edit_phone(old_phone, new_phone)
    return f"Phone number for {name} updated successfully."


@input_error
def show_phone(args, book):
    """Показує номер телефону контакту. Формат: name"""
    if len(args) < 1:
        return "Error: Please provide a name."
    
    name = args[0]
    record = book.find(name)
    
    if record is None:
        return f"Contact '{name}' not found."
    
    if not record.phones:
        return f"{name} has no phone numbers."
    
    phones = ', '.join(p.value for p in record.phones)
    return f"{name}'s phone numbers: {phones}"

@input_error
def show_all(book):
    """Показує всі контакти в адресній книзі."""
    if not book.data:
        return "Address book is empty."
    
    result = "All contacts:\n"
    for name, record in book.data.items():
        phones = ', '.join(p.value for p in record.phones)
        birthday_info = ""
        if record.birthday:
            birthday_info = f", birthday: {record.birthday.value.strftime(BIRTHDAY_FORMAT)}"
        result += f"  {name}: {phones}{birthday_info}\n"
    
    return result.strip()

@input_error
def add_birthday(args, book):
    """Додає день народження до контакту. Формат: name DD.MM.YYYY"""
    if len(args) < 2:
        return "Error: Please provide name and birthday (DD.MM.YYYY)."
    
    name = args[0]
    birthday = args[1]
    
    record = book.find(name)
    if record is None:
        return f"Contact '{name}' not found."
    
    record.add_birthday(birthday)
    return f"Birthday added for {name}."


@input_error
def show_birthday(args, book):
    """Показує день народження контакту. Формат: name"""
    if len(args) < 1:
        return "Error: Please provide a name."
    
    name = args[0]
    record = book.find(name)
    
    if record is None:
        return f"Contact '{name}' not found."
    
    if record.birthday is None:
        return f"{name} has no birthday set."
    
    return f"{name}'s birthday: {record.birthday.value.strftime(BIRTHDAY_FORMAT)}"


@input_error
def birthdays(args, book):
    """Показує дні народження на наступному тижні."""
    upcoming = book.get_upcoming_birthdays()
    
    if not upcoming:
        return "No upcoming birthdays in the next week."
    
    result = "Upcoming birthdays:\n"
    for user in upcoming:
        result += f"  {user['name']}: {user['congratulation_date']}\n"
    
    return result.strip()


def parse_input(user_input: str) -> tuple:
    """Парсить введений користувачем рядок."""
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


def main():
    """Головна функція бота з CLI інтерфейсом."""
    book = AddressBook()
    print("Welcome to the assistant bot!")
    
    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_phone(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()


