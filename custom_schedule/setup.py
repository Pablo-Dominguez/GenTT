
import setuptools

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setuptools.setup(
    name='custom_schedule',
    version='0.0.3',
    author='Pablo Dominguez',
    author_email='47780622+Pablo-Dominguez@users.noreply.github.com',
    description='Testing installation of custom package',
    long_description=long_description,
    long_description_content_type="text/markdown",
    url='https://github.com/jbalbas/GenTT',
    project_urls = {
        "Bug Tracker": "https://github.com/jbalbas/GenTT/issues"
    },
    license='MIT',
    packages=['custom_schedule'],
)