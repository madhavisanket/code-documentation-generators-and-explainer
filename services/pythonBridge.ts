import { PythonShell } from 'python-shell';
import path from 'path';

export class PythonService {
    static async generateDocs(code: string, language: string): Promise<string> {
        return new Promise((resolve, reject) => {
            const options = {
                scriptPath: path.join(__dirname, '../services'),
                args: [code, language]
            };

            PythonShell.run('doc_generator.py', options).then(results => {
                resolve(results ? results[0] : '');
            }).catch(err => {
                reject(err);
            });
        });
    }
}