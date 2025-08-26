import pyperclip
import os
import re
import uuid
import subprocess
import sys

def get_clipboard_text():
    """Get text from clipboard"""
    try:
        return pyperclip.paste()
    except Exception as e:
        print(f"Error accessing clipboard: {e}")
        return None

def extract_code_blocks(markdown_text):
    """Extract code blocks from markdown text with their language tags"""
    # Pattern to match markdown code blocks with language specification
    pattern = r"```(\w+)?\s*\n(.*?)\n```"
    code_blocks = re.findall(pattern, markdown_text, re.DOTALL)
    return code_blocks

def extract_filename_from_first_line(text):
    """Extract a potential filename from the first line of markdown"""
    lines = text.split('\n')
    if lines:
        first_line = lines[0].strip()
        # Remove markdown header markers and clean up
        if first_line.startswith('#'):
            first_line = re.sub(r'^#+\s*', '', first_line)
        # Remove invalid filename characters
        first_line = re.sub(r'[<>:"/\\|?*]', '', first_line)
        if first_line and '.' in first_line:  # Has an extension
            return first_line.strip()
    return None

def generate_filename(extension=None):
    """Generate a random filename with optional extension"""
    random_name = str(uuid.uuid4())[:8]
    if extension:
        return f"{random_name}.{extension}"
    return random_name

def get_extension_from_language(language):
    """Map language to common file extension"""
    extension_map = {
        'bash': 'sh',
        'shell': 'sh',
        'sh': 'sh',
        'javascript': 'js',
        'js': 'js',
        'typescript': 'ts',
        'ts': 'ts',
        'tsx': 'tsx',
        'jsx': 'jsx',
        'python': 'py',
        'py': 'py',
        'html': 'html',
        'css': 'css',
        'json': 'json',
        'markdown': 'md',
        'md': 'md',
        'text': 'txt',
        'java': 'java',
        'cpp': 'cpp',
        'c': 'c',
        'php': 'php',
        'ruby': 'rb',
        'go': 'go',
        'rust': 'rs',
        'sql': 'sql',
        'swift': 'swift',
        'kotlin': 'kt',
    }
    return extension_map.get(language.lower(), 'txt')

def save_code_to_file(code, language=None, filename=None):
    """Save code to a file with appropriate name"""
    if not filename:
        extension = get_extension_from_language(language) if language else 'txt'
        filename = generate_filename(extension)
    
    # Ensure filename is safe
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    
    # Check if file already exists and modify name if needed
    base, ext = os.path.splitext(filename)
    counter = 1
    original_filename = filename
    
    while os.path.exists(filename):
        filename = f"{base}_{counter}{ext}"
        counter += 1
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(code)
        print(f"✓ Saved code to: {filename}")
        return filename, language
    except Exception as e:
        print(f"✗ Error saving file {filename}: {e}")
        return None, None

def execute_bash_code_directly(code, language):
    """Execute bash code directly without saving to file"""
    print(f"\n🔍 Found {language} code block:")
    print("-" * 50)
    print(code[:200] + "..." if len(code) > 200 else code)
    print("-" * 50)
    
    response = input(f"Do you want to execute this {language} code? (y/N): ").strip().lower()
    
    if response in ['y', 'yes']:
        try:
            print("🚀 Executing code...")
            
            # Execute the code
            if os.name == 'nt':  # Windows
                result = subprocess.run(['powershell', '-Command', code], 
                                      capture_output=True, text=True, timeout=30)
            else:  # Unix-like systems
                result = subprocess.run(['bash', '-c', code], 
                                      capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("✅ Execution successful!")
                if result.stdout.strip():
                    print("Output:")
                    print(result.stdout)
            else:
                print("❌ Execution failed!")
                if result.stderr.strip():
                    print("Error:")
                    print(result.stderr)
                    
        except subprocess.TimeoutExpired:
            print("⏰ Execution timed out after 30 seconds")
        except Exception as e:
            print(f"❌ Error executing code: {e}")
    else:
        print("⏭️  Execution skipped.")

def handle_code_block(code, language, i, first_line_filename):
    """Handle a code block based on its language"""
    language = language.lower() if language else 'text'
    
    # For bash/shell scripts, don't save - ask to execute directly
    if language in ['bash', 'shell', 'sh']:
        execute_bash_code_directly(code, language)
        return None, None
    
    # For other languages, save to file
    else:
        # Use first line filename only for the first code block
        filename = first_line_filename if i == 0 and first_line_filename else None
        return save_code_to_file(code, language, filename)

def main():
    print("📋 Clipboard Code Extractor")
    print("=" * 50)
    
    # Get text from clipboard
    clipboard_text = get_clipboard_text()
    if not clipboard_text:
        print("❌ No text found in clipboard or unable to access clipboard.")
        return
    
    # Extract filename from first line if available
    first_line_filename = extract_filename_from_first_line(clipboard_text)
    
    # Extract code blocks from markdown with their languages
    code_blocks = extract_code_blocks(clipboard_text)
    
    if not code_blocks:
        print("❌ No code blocks found in the clipboard text.")
        return
    
    print(f"✅ Found {len(code_blocks)} code block(s).")
    
    # Process each code block
    saved_files = []
    for i, (language, code) in enumerate(code_blocks):
        print(f"\nProcessing code block {i + 1} ({language or 'no language'})...")
        saved_file, lang = handle_code_block(code, language, i, first_line_filename)
        if saved_file:
            saved_files.append((saved_file, lang))
    
    print(f"\n{'=' * 50}")
    if saved_files:
        print(f"✅ Successfully saved {len(saved_files)} file(s):")
        for filename, lang in saved_files:
            print(f"  - {filename} ({lang})")
    else:
        print("ℹ️  No files were saved (only bash scripts found or user cancelled).")

if __name__ == "__main__":
    # Check if pyperclip is installed, if not, install it
    try:
        import pyperclip
    except ImportError:
        print("📦 pyperclip module not found. Installing it now...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyperclip"])
        import pyperclip
    
    main()