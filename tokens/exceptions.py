from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return response

    status_code = response.status_code
    default_code = f"HTTP_{status_code}"

    if isinstance(response.data, dict):
        if "code" not in response.data:
            response.data["code"] = default_code
        if "detail" not in response.data and "message" in response.data:
            response.data["detail"] = response.data["message"]
    else:
        response.data = {
            "detail": str(response.data),
            "code": default_code,
        }

    return response
