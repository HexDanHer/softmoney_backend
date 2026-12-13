from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """Páginas de 20 registros, ampliables con `?page_size=` hasta 200."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 200
