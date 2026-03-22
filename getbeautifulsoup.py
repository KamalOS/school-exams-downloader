"""
Get BeautiflSoup object from a URL.
"""

from bs4 import BeautifulSoup
from tkinter.messagebox import showerror
from requests import get, exceptions


def get_beautifulsoup(url: str, lang: str) -> BeautifulSoup:
    """Returns BeautifulSoup object of the webpage lives in url."""

    def get_html(url: str, lang: str) -> str:
        """Returns html text of the webpage lives in url."""
        cookies = {'as_language': lang}
        try:
            request = get(url, cookies=cookies)
        except exceptions.HTTPError as error:
            showerror("HTTPError", message=error)
        except exceptions.ConnectionError:
            showerror("ConnectionError", message=f"Failed to connect to the server at:\n{url}")
        # catch all requests exceptions
        except exceptions.RequestException as exception:
            showerror("RequestException", message=exception)
        # return the html after the request is done
        else:
            return request.text
        # return None after the exception
        return None
    
    req =  get_html(url, lang)

    if req is None:
        return None

    html = BeautifulSoup(req, "html.parser")
    return html
