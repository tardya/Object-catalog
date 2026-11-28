class CatalogError(Exception):
    """Базовое исключение для ошибок каталога."""

class InvalidEntityError(CatalogError):
    """Попытка создать или использовать некорректную сущность."""

class DuplicateIDError(CatalogError):
    """Попытка добавить объект с уже существующим идентификатором."""

class NotFoundObjectError(CatalogError):
    """Объект с указанным идентификатором не найден в каталоге."""

class NotSupportedFormatError(CatalogError):
    """Формат загруженных данных не поддерживается."""

class BrokenFileError(CatalogError):
    """Попытка чтения поврежденного файла."""