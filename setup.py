"""
Setup entry points
"""
from setuptools import setup, find_packages

setup(
    entry_points={
        'console_scripts': [
            'llm-orchestration=llm_orchestration.cli:cli',
        ],
    },
)
