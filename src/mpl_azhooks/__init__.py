import importlib.metadata


try:
    __version__ = importlib.metadata.version("mpl-azhooks")
except ImportError:
    __version__ = "0+unknown"
