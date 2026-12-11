
import setuptools

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setuptools.setup(
    name='custom_schedule',
    version='0.0.3',
    author='Pablo Dominguez',
    author_email='47780622+Pablo-Dominguez@users.noreply.github.com',
    description='Domain model (schedule, course, section, instructor, classroom, timeslot) for the GenTT timetabling research prototype',
    long_description=long_description,
    long_description_content_type="text/markdown",
    url='https://github.com/Pablo-Dominguez/GenTT',
    project_urls = {
        "Bug Tracker": "https://github.com/Pablo-Dominguez/GenTT/issues"
    },
    license='GPL-3.0-only',
    python_requires='>=3.10',
    packages=['custom_schedule'],
)