from setuptools import setup, find_packages

setup(
    name='sublist3r-pro',
    version='1.1.0',
    description='Enhanced subdomain enumeration tool - Sublist3r fork with rich output formats',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    author='Sublist3r-Pro',
    url='https://github.com/cailonglong03/Sublist3r-Pro',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'requests>=2.25.0',
        'dnspython>=2.0.0',
        'beautifulsoup4>=4.9.0',
    ],
    entry_points={
        'console_scripts': [
            'sublist3r-pro = sublist3r_pro.cli:interactive',
        ],
    },
    classifiers=[
        'Programming Language :: Python :: 3',
        'Environment :: Console',
        'Topic :: Security',
    ],
    python_requires='>=3.6',
)
