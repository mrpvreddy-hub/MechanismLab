"""Keep Matplotlib off the screen during tests."""

import matplotlib

matplotlib.use("Agg")
