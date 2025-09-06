import React, { useState } from 'react';
import { useColorMode } from '@docusaurus/theme-common';
import { OpenAIService } from './services/openaiService';
import { PythonService } from './services/pythonBridge';

interface Props {
    children: string;
    language: string;
}

export default function UnifiedDocBlock({ children, language }: Props) {
    const [explanation, setExplanation] = useState('');
    const [documentation, setDocumentation] = useState('');
    const [loading, setLoading] = useState(false);
    const { colorMode } = useColorMode();
    const openaiService = new OpenAIService();

    const handleExplain = async () => {
        setLoading(true);
        try {
            const [aiExplanation, generatedDocs] = await Promise.all([
                openaiService.explainCode(children, language),
                PythonService.generateDocs(children, language)
            ]);
            
            setExplanation(aiExplanation);
            setDocumentation(generatedDocs);
        } catch (error) {
            console.error('Error:', error);
        }
        setLoading(false);
    };

    return (
        <div className="unified-doc-block">
            <pre className={`language-${language}`}>
                <code>{children}</code>
            </pre>
            <div className="controls">
                <button
                    onClick={handleExplain}
                    className={`explain-button ${colorMode}`}
                    disabled={loading}
                >
                    {loading ? 'Processing...' : 'Analyze Code'}
                </button>
            </div>
            {(explanation || documentation) && (
                <div className={`results ${colorMode}`}>
                    {explanation && (
                        <div className="explanation">
                            <h4>AI Explanation:</h4>
                            <p>{explanation}</p>
                        </div>
                    )}
                    {documentation && (
                        <div className="documentation">
                            <h4>Generated Documentation:</h4>
                            <div dangerouslySetInnerHTML={{ __html: documentation }} />
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}