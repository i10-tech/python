#!/usr/bin/env python

import os
import re

from setuptools import find_packages, setup

# Read the version without importing the package (its deps may not be installed)
with open("i10/version.py", encoding="utf8") as f:
    version = re.search(r'__version__ = "([^"]+)"', f.read()).group(1)

if os.path.exists("requirements.txt"):
    install_requires = open("requirements.txt").readlines()
else:
    install_requires = ["requests>=2.33.0", "typing_extensions>=4.4.0"]

setup(
    name="i10-sdk",
    version=version,
    description="Python library for the i10 API.",
    long_description=open("README.md", encoding="utf8").read(),
    long_description_content_type="text/markdown",
    author="i10",
    license="MIT",
    url="https://github.com/i10-tech/python",
    project_urls={
        "Documentation": "https://docs.i10.tech",
        "Homepage": "https://i10.tech",
        "Source": "https://github.com/i10-tech/python",
        "Issues": "https://github.com/i10-tech/python/issues",
    },
    packages=find_packages(exclude=["tests", "tests.*"]),
    package_data={"i10": ["py.typed"]},
    install_requires=install_requires,
    extras_require={
        "async": ["httpx>=0.25.1"],
    },
    zip_safe=False,
    python_requires=">=3.10",
    keywords=["email", "email platform"],
    classifiers=[
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Natural Language :: English",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.14",
        "Programming Language :: Python :: 3.15",
    ],
)
