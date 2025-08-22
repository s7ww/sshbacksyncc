from setuptools import setup, find_packages

setup(
    name="sshsync",  # package name
    version="0.1.0",  # version
    packages=find_packages(),
    install_requires=[
        "paramiko",   # example dependency
    ],
    entry_points={
        "console_scripts": [
            "sshsync=sshsync.main:main",  # runs sshsync/main.py -> main()
        ],
    },
    author="Your Name",
    description="A simple SSH sync tool",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/s7ww/sshbacksync",  # replace with your repo
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.6",
)
