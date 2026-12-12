def add_retry_after_header(result, generator, request, public):
    """Добавляет в OpenAPI заголовок Retry-After у всех ответов 429."""
    for methods in result.get("paths", {}).values():
        for method, operation in methods.items():
            if method.startswith("x-") or not isinstance(operation, dict):
                continue
            response = operation.get("responses", {}).get("429")
            if not response:
                continue
            headers = response.setdefault("headers", {})
            headers["Retry-After"] = {
                "description": "Секунды до повторного запроса",
                "schema": {"type": "integer", "minimum": 1},
            }
    return result
