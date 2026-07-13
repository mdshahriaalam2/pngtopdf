<<<<<<< HEAD
# PNG to PDF Converter

A polished, offline-capable PNG-to-PDF converter built with Python. It combines a modern Tkinter desktop interface with a command-line workflow so you can convert one image or a whole batch into a single PDF quickly and reliably.

## Project Overview

This project was created to make PNG-to-PDF conversion simple, fast, and user-friendly for personal, academic, and professional use. The app supports:

- single-file and multi-file conversion
- folder-based batch import
- configurable PDF page size, orientation, and margins
- DPI and quality settings
- light/dark theme support
- persistent settings and log output

## GitHub Profile

- GitHub: mdshahrialam2
- Author: MD Shahria Alam
- Email: alammdshahria@gmail.com

## Features

- Add one or more PNG files
- Import all PNG files from a selected folder
- Reorder images before conversion
- Customize paper size, orientation, margins, and DPI
- Generate a single PDF from multiple images
- Save preferences for later sessions
- Store conversion logs in the logs directory
- Run from the GUI or from the command line

## Screenshots

Placeholder for screenshots:

- Main conversion window
- Batch import view
- Completed PDF output

## Installation

### Requirements

- Python 3.10 or newer
- pip

### Install dependencies

```bash
py -3.14 -m pip install -r requirements.txt
```

## Usage

### Graphical User Interface

Run the app with:

```bash
py -3.14 main.py
```

### Command Line Interface

Convert PNG images from the terminal:

```bash
py -3.14 main.py --input image1.png image2.png --output output/result.pdf
```

You can also pass a folder:

```bash
py -3.14 main.py --input images_folder --output output/result.pdf
```

## Project Structure

```text
img to pdf/
├── core/           # conversion logic
├── gui/            # Tkinter interface
├── config/         # settings persistence
├── utils/          # logging helpers
├── tests/          # unit tests
├── logs/           # runtime logs
├── output/         # generated PDFs
├── main.py         # app entry point
└── requirements.txt
```

## Testing

Run the test suite with:

```bash
py -3.14 -m pytest -q
```

## Build Instructions

To build a standalone executable with PyInstaller:

```bash
py -3.14 -m pip install pyinstaller
py -3.14 -m PyInstaller --onefile main.py
```

## Troubleshooting

- If you get a missing module error, reinstall requirements:
  ```bash
  py -3.14 -m pip install -r requirements.txt
  ```
- If no PDF is created, verify that the selected files are valid PNG images.
- If the GUI does not start correctly, make sure your Python installation includes Tkinter support.

## FAQ

### Is this app offline?
Yes. All conversion is done locally and does not require internet access.

### Can I convert many images at once?
Yes. The app is designed to handle batches of images efficiently.

### Does it preserve image quality?
The converter uses Pillow and ReportLab to render PNGs into a PDF while preserving the input content.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Contributing

Contributions are welcome. Feel free to open issues or submit pull requests for improvements, new features, or bug fixes.

=======
# PNG to PDF Converter

A polished, offline-capable PNG-to-PDF converter built with Python. It combines a modern Tkinter desktop interface with a command-line workflow so you can convert one image or a whole batch into a single PDF quickly and reliably.

## Project Overview

This project was created to make PNG-to-PDF conversion simple, fast, and user-friendly for personal, academic, and professional use. The app supports:

- single-file and multi-file conversion
- folder-based batch import
- configurable PDF page size, orientation, and margins
- DPI and quality settings
- light/dark theme support
- persistent settings and log output

## GitHub Profile

- GitHub: mdshahrialam2
- Author: MD Shahria Alam
- Email: alammdshahria@gmail.com

## Features

- Add one or more PNG files
- Import all PNG files from a selected folder
- Reorder images before conversion
- Customize paper size, orientation, margins, and DPI
- Generate a single PDF from multiple images
- Save preferences for later sessions
- Store conversion logs in the logs directory
- Run from the GUI or from the command line

## Screenshots

Placeholder for screenshots:

- Main conversion window
- Batch import view
- Completed PDF output

## Installation

### Requirements

- Python 3.10 or newer
- pip

### Install dependencies

```bash
py -3.14 -m pip install -r requirements.txt
```

## Usage

### Graphical User Interface

Run the app with:

```bash
py -3.14 main.py
```

### Command Line Interface

Convert PNG images from the terminal:

```bash
py -3.14 main.py --input image1.png image2.png --output output/result.pdf
```

You can also pass a folder:

```bash
py -3.14 main.py --input images_folder --output output/result.pdf
```

## Project Structure

```text
img to pdf/
├── core/           # conversion logic
├── gui/            # Tkinter interface
├── config/         # settings persistence
├── utils/          # logging helpers
├── tests/          # unit tests
├── logs/           # runtime logs
├── output/         # generated PDFs
├── main.py         # app entry point
└── requirements.txt
```

## Testing

Run the test suite with:

```bash
py -3.14 -m pytest -q
```

## Build Instructions

To build a standalone executable with PyInstaller:

```bash
py -3.14 -m pip install pyinstaller
py -3.14 -m PyInstaller --onefile main.py
```

## Troubleshooting

- If you get a missing module error, reinstall requirements:
  ```bash
  py -3.14 -m pip install -r requirements.txt
  ```
- If no PDF is created, verify that the selected files are valid PNG images.
- If the GUI does not start correctly, make sure your Python installation includes Tkinter support.

## FAQ

### Is this app offline?
Yes. All conversion is done locally and does not require internet access.

### Can I convert many images at once?
Yes. The app is designed to handle batches of images efficiently.

### Does it preserve image quality?
The converter uses Pillow and ReportLab to render PNGs into a PDF while preserving the input content.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Contributing

Contributions are welcome. Feel free to open issues or submit pull requests for improvements, new features, or bug fixes.

>>>>>>> 51f7236f0f96221bbb686d26ee1f58664c4d421d
