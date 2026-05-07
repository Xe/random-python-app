from fasthtml.common import *

app, rt = fast_app()


@rt
def index():
    return Titled("Hello", H1("Hello World"))


serve()
