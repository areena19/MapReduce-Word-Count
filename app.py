from flask import Flask, render_template, request, jsonify
from multiprocessing import Pool, cpu_count, freeze_support
from collections import defaultdict
import os
import re
import time
import tempfile 
import shutil   

app = Flask(__name__)

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
ALLOWED_EXTENSIONS = {'txt'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def clean_word(word):
    return re.sub(r'[^a-z0-9\']+', '', word.lower())

# ==============================================================================
# SYSTEM 1: IN-MEMORY PARALLEL PROCESSING (Your original app.py logic)
# ==============================================================================

def count_words_in_memory(lines):
    """Worker logic for the in-memory system."""
    word_count = defaultdict(int)
    for line in lines:
        for word in line.strip().split():
            cleaned_word = clean_word(word)
            if cleaned_word:
                word_count[cleaned_word] += 1
    return word_count

def process_file_in_memory(file_stream):
    """The main controller for the in-memory parallel approach."""
    start_time = time.time()
    try:
        lines = [line.decode('utf-8', errors='ignore') for line in file_stream]
        if not lines:
            raise ValueError("Empty file or no readable content")
        
        num_workers = cpu_count()
        chunk_size = (len(lines) + num_workers - 1) // num_workers
        chunks = [lines[i:i+chunk_size] for i in range(0, len(lines), chunk_size)]
        
        with Pool(num_workers) as pool:
            results = pool.map(count_words_in_memory, chunks)
        
        final_counts = defaultdict(int)
        for result in results:
            for word, count in result.items():
                final_counts[word] += count
        
        sorted_counts = sorted(final_counts.items(), key=lambda x: (-x[1], x[0]))
        duration = time.time() - start_time

        return {
            'status': 'success',
            'result': sorted_counts,
            'metadata': {
                'mode': 'In-Memory Parallel',
                'workers_used': num_workers,
                'chunks_created': len(chunks),
                'unique_words': len(sorted_counts),
                'processing_time': round(duration, 4)
            }
        }
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


# ==============================================================================
# SYSTEM 2: FILE-BASED DISTRIBUTED SIMULATION (New Merged Logic)
# ==============================================================================

def file_based_worker(chunk_filepath):
    """
    This is our new "worker_node.py".
    It reads from one file and writes to another, communicating ONLY via the filesystem.
    """
    word_count = defaultdict(int)
    try:
        with open(chunk_filepath, 'r', encoding='utf-8') as f:
            for line in f:
                for word in line.strip().split():
                    cleaned_word = clean_word(word)
                    if cleaned_word:
                        word_count[cleaned_word] += 1

        # Define the output file for this worker's results
        output_filepath = f"{chunk_filepath}_result.txt"
        with open(output_filepath, 'w', encoding='utf-8') as out:
            for word, count in word_count.items():
                out.write(f"{word} {count}\n")
        
        return output_filepath # Return the path of the result file
    except Exception as e:
        # In a real system, you'd have more robust error logging
        print(f"Error in worker processing {chunk_filepath}: {e}")
        return None

def process_file_distributed_simulation(file_stream):
    start_time = time.time()
    temp_dir = tempfile.mkdtemp()
    
    try:
        lines = [line.decode('utf-8', errors='ignore') for line in file_stream]
        if not lines:
            raise ValueError("Empty file or no readable content")

        num_workers = cpu_count()
        chunk_size = (len(lines) + num_workers - 1) // num_workers
        chunk_filepaths = []
        for i in range(num_workers):
            start = i * chunk_size
            end = start + chunk_size
            chunk_lines = lines[start:end]
            if not chunk_lines:
                continue

            chunk_filepath = os.path.join(temp_dir, f"chunk_{i}.txt")
            with open(chunk_filepath, 'w', encoding='utf-8') as f:
                f.writelines(chunk_lines)
            chunk_filepaths.append(chunk_filepath)
        
        # --- MAP PHASE (like master.py) ---
        # Run the file-based workers in parallel
        with Pool(num_workers) as pool:
            result_filepaths = pool.map(file_based_worker, chunk_filepaths)
        
        # --- REDUCE PHASE (like master.py's reduce_results) ---
        final_counts = defaultdict(int)
        for result_file in result_filepaths:
            if result_file and os.path.exists(result_file):
                with open(result_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        parts = line.strip().split()
                        if len(parts) == 2:
                            word, count = parts
                            final_counts[word] += int(count)
        
        sorted_counts = sorted(final_counts.items(), key=lambda x: (-x[1], x[0]))
        duration = time.time() - start_time

        return {
            'status': 'success',
            'result': sorted_counts,
            'metadata': {
                'mode': 'Distributed Simulation (File-Based)',
                'workers_used': num_workers,
                'chunks_created': len(chunk_filepaths),
                'unique_words': len(sorted_counts),
                'processing_time': round(duration, 4)
            }
        }

    except Exception as e:
        return {'status': 'error', 'message': str(e)}
    finally:
        # --- CLEANUP PHASE ---
        # Always remove the temporary directory and its contents
        shutil.rmtree(temp_dir)


@app.route('/')
def index():
    return render_template('index.html')

# Keep the original route for the in-memory version
@app.route('/run', methods=['POST'])
def run_in_memory():
    # ... your original /run route logic here ...
    # This will call process_file_in_memory
    if 'file' not in request.files: return jsonify({'status': 'error', 'message': 'No file part'}), 400
    uploaded_file = request.files['file']
    if uploaded_file.filename == '': return jsonify({'status': 'error', 'message': 'No selected file'}), 400
    if not allowed_file(uploaded_file.filename): return jsonify({'status': 'error', 'message': 'Invalid file type'}), 400
    
    result = process_file_in_memory(uploaded_file.stream)
    if result['status'] == 'error': return jsonify(result), 400
    return jsonify(result)

# Add a NEW route for the distributed simulation
@app.route('/run-distributed', methods=['POST'])
def run_distributed():
    if 'file' not in request.files: return jsonify({'status': 'error', 'message': 'No file part'}), 400
    uploaded_file = request.files['file']
    if uploaded_file.filename == '': return jsonify({'status': 'error', 'message': 'No selected file'}), 400
    if not allowed_file(uploaded_file.filename): return jsonify({'status': 'error', 'message': 'Invalid file type'}), 400
    
    result = process_file_distributed_simulation(uploaded_file.stream)
    if result['status'] == 'error': return jsonify(result), 400
    return jsonify(result)


if __name__ == '__main__':
    freeze_support()
    app.run(debug=True) 