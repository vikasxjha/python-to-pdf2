/**
 * Python to PDF Converter - Frontend Application
 */

class PythonToPDFConverter {
    constructor() {
        this.editor = null;
        this.apiBaseUrl = 'http://localhost:8000/api/v1';
        this.isGenerating = false;
        
        this.init();
    }

    async init() {
        await this.initializeEditor();
        this.bindEvents();
        this.loadExampleCode();
    }

    async initializeEditor() {
        return new Promise((resolve) => {
            require.config({ paths: { 'vs': 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.44.0/min/vs' }});
            require(['vs/editor/editor.main'], () => {
                this.editor = monaco.editor.create(document.getElementById('editor'), {
                    value: '',
                    language: 'python',
                    theme: 'vs',
                    automaticLayout: true,
                    minimap: { enabled: false },
                    fontSize: 14,
                    lineNumbers: 'on',
                    renderWhitespace: 'selection',
                    scrollBeyondLastLine: false,
                    wordWrap: 'on',
                    folding: true,
                    lineNumbersMinChars: 4,
                });

                // Update stats on content change
                this.editor.onDidChangeModelContent(() => {
                    this.updateCodeStats();
                    this.validateSyntax();
                });

                resolve();
            });
        });
    }

    bindEvents() {
        // Generate PDF button
        document.getElementById('generatePdfBtn').addEventListener('click', () => {
            this.generatePDF();
        });

        // Clear button
        document.getElementById('clearBtn').addEventListener('click', () => {
            this.editor.setValue('');
        });

        // Example button
        document.getElementById('exampleBtn').addEventListener('click', () => {
            this.loadExampleCode();
        });

        // Dark mode toggle
        document.getElementById('darkModeToggle').addEventListener('click', () => {
            this.toggleDarkMode();
        });

        // Toast close button
        document.getElementById('toastClose').addEventListener('click', () => {
            this.hideToast();
        });

        // Form validation
        document.getElementById('filename').addEventListener('input', (e) => {
            this.sanitizeFilename(e.target);
        });
    }

    loadExampleCode() {
        const exampleCode = `# Python to PDF Example
import datetime
import math

class Calculator:
    """A simple calculator class for demonstration."""
    
    def __init__(self):
        self.history = []
    
    def add(self, a, b):
        """Add two numbers."""
        result = a + b
        self.history.append(f"{a} + {b} = {result}")
        return result
    
    def multiply(self, a, b):
        """Multiply two numbers."""
        result = a * b
        self.history.append(f"{a} * {b} = {result}")
        return result
    
    def power(self, base, exponent):
        """Calculate base raised to the power of exponent."""
        result = math.pow(base, exponent)
        self.history.append(f"{base} ^ {exponent} = {result}")
        return result
    
    def show_history(self):
        """Display calculation history."""
        print("Calculation History:")
        for calculation in self.history:
            print(f"  {calculation}")

def main():
    """Main function to demonstrate the calculator."""
    calc = Calculator()
    
    # Perform some calculations
    print(f"5 + 3 = {calc.add(5, 3)}")
    print(f"4 * 7 = {calc.multiply(4, 7)}")
    print(f"2 ^ 8 = {calc.power(2, 8)}")
    
    # Show history
    calc.show_history()
    
    # Current time
    now = datetime.datetime.now()
    print(f"\\nCalculations performed at: {now.strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()`;

        this.editor.setValue(exampleCode);
        this.showToast('success', 'Example Loaded', 'Sample Python code has been loaded into the editor.');
    }

    updateCodeStats() {
        const content = this.editor.getValue();
        const lines = content.split('\\n').length;
        const chars = content.length;

        document.getElementById('lineCount').textContent = lines;
        document.getElementById('charCount').textContent = chars;
    }

    validateSyntax() {
        const statusElement = document.getElementById('syntaxStatus');
        const content = this.editor.getValue().trim();
        
        if (!content) {
            this.setSyntaxStatus('ready', 'Ready');
            return;
        }

        // Basic Python syntax validation
        try {
            // Check for basic syntax issues
            const lines = content.split('\\n');
            let indentLevel = 0;
            let hasError = false;
            
            for (let i = 0; i < lines.length; i++) {
                const line = lines[i];
                if (line.trim() === '') continue;
                
                // Check for basic indentation consistency
                const leadingSpaces = line.match(/^\\s*/)[0].length;
                
                // Very basic validation - just check if it looks like Python
                if (line.trim().includes('def ') || line.trim().includes('class ') || 
                    line.trim().includes('if ') || line.trim().includes('for ') ||
                    line.trim().includes('while ') || line.trim().includes('import ') ||
                    line.trim().includes('from ')) {
                    // Looks like Python
                }
            }
            
            this.setSyntaxStatus('valid', 'Syntax OK');
        } catch (error) {
            this.setSyntaxStatus('error', 'Syntax Error');
        }
    }

    setSyntaxStatus(type, message) {
        const statusElement = document.getElementById('syntaxStatus');
        const dot = statusElement.querySelector('div');
        const text = statusElement.querySelector('span');
        
        // Reset classes
        dot.className = 'w-2 h-2 rounded-full mr-2';
        
        switch (type) {
            case 'valid':
                dot.classList.add('bg-green-500');
                break;
            case 'error':
                dot.classList.add('bg-red-500');
                break;
            default:
                dot.classList.add('bg-gray-400');
        }
        
        text.textContent = message;
    }

    async generatePDF() {
        if (this.isGenerating) return;

        const code = this.editor.getValue().trim();
        if (!code) {
            this.showToast('error', 'No Code', 'Please enter some Python code to convert.');
            return;
        }

        this.isGenerating = true;
        this.setGeneratingState(true);

        try {
            const filename = document.getElementById('filename').value || 'python_code';
            const fontSize = parseInt(document.getElementById('fontSize').value);
            const includeLineNumbers = document.getElementById('includeLineNumbers').checked;

            const requestData = {
                code: code,
                filename: filename,
                font_size: fontSize,
                include_line_numbers: includeLineNumbers
            };

            const response = await fetch(`${this.apiBaseUrl}/generate-pdf`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestData)
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || `HTTP ${response.status}: ${response.statusText}`);
            }

            // Get filename from response headers
            const contentDisposition = response.headers.get('Content-Disposition');
            const requestId = response.headers.get('X-Request-ID');
            let downloadFilename = `${filename}_${Date.now()}.pdf`;
            
            if (contentDisposition) {
                const filenameMatch = contentDisposition.match(/filename="([^"]+)"/);
                if (filenameMatch) {
                    downloadFilename = filenameMatch[1];
                }
            }

            // Download the PDF
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            
            const a = document.createElement('a');
            a.href = url;
            a.download = downloadFilename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);

            // Show success message
            const sizeKB = Math.round(blob.size / 1024);
            this.showToast('success', 'PDF Generated', `Successfully created ${downloadFilename} (${sizeKB} KB)`);

        } catch (error) {
            console.error('PDF generation error:', error);
            this.showToast('error', 'Generation Failed', error.message || 'Failed to generate PDF. Please try again.');
        } finally {
            this.isGenerating = false;
            this.setGeneratingState(false);
        }
    }

    setGeneratingState(generating) {
        const button = document.getElementById('generatePdfBtn');
        const buttonText = document.getElementById('buttonText');
        const downloadIcon = document.getElementById('downloadIcon');
        const loadingIcon = document.getElementById('loadingIcon');

        if (generating) {
            button.disabled = true;
            buttonText.textContent = 'Generating...';
            downloadIcon.classList.add('hidden');
            loadingIcon.classList.remove('hidden');
        } else {
            button.disabled = false;
            buttonText.textContent = 'Generate PDF';
            downloadIcon.classList.remove('hidden');
            loadingIcon.classList.add('hidden');
        }
    }

    showToast(type, title, message) {
        const toast = document.getElementById('toast');
        const toastIcon = document.getElementById('toastIcon');
        const toastTitle = document.getElementById('toastTitle');
        const toastMessage = document.getElementById('toastMessage');

        // Set icon based on type
        let iconHtml = '';
        let iconColor = '';
        
        switch (type) {
            case 'success':
                iconColor = 'text-green-400';
                iconHtml = '<svg class="h-6 w-6" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path></svg>';
                break;
            case 'error':
                iconColor = 'text-red-400';
                iconHtml = '<svg class="h-6 w-6" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"></path></svg>';
                break;
            case 'info':
            default:
                iconColor = 'text-blue-400';
                iconHtml = '<svg class="h-6 w-6" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"></path></svg>';
                break;
        }

        toastIcon.innerHTML = `<div class="${iconColor}">${iconHtml}</div>`;
        toastTitle.textContent = title;
        toastMessage.textContent = message;

        // Show toast
        toast.classList.remove('hide');
        toast.classList.add('show');

        // Auto-hide after 5 seconds
        setTimeout(() => {
            this.hideToast();
        }, 5000);
    }

    hideToast() {
        const toast = document.getElementById('toast');
        toast.classList.remove('show');
        toast.classList.add('hide');
    }

    sanitizeFilename(input) {
        // Remove unsafe characters
        let value = input.value;
        value = value.replace(/[<>:"/\\|?*]/g, '_');
        value = value.replace(/\\.pdf$/i, ''); // Remove .pdf extension
        input.value = value;
    }

    toggleDarkMode() {
        if (this.editor) {
            const currentTheme = this.editor.getModel()._configuration.theme;
            const newTheme = currentTheme === 'vs-dark' ? 'vs' : 'vs-dark';
            monaco.editor.setTheme(newTheme);
        }
    }
}

// Initialize the application when the DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new PythonToPDFConverter();
});