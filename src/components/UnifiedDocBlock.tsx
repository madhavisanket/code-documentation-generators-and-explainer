import React, { useState } from 'react';
import { useColorMode } from '@docusaurus/theme-common';
import { OpenAIService } from '../services/openaiService';

interface Props {
    children: string;
    language: string;
}

export default function UnifiedDocBlock({ children, language }: Props) {
    const [explanation, setExplanation] = useState<string>('');
    const [error, setError] = useState<string>('');
    const [loading, setLoading] = useState<boolean>(false);
    const { colorMode } = useColorMode();
    const openaiService = new OpenAIService();

    const handleExplain = async () => {
        setLoading(true);
        setError('');
        try {
            const aiExplanation = await openaiService.explainCode(children, language);
            if (aiExplanation) {
                setExplanation(aiExplanation);
            } else {
                setError('Failed to generate explanation');
            }
        } catch (error) {
            console.error('Error:', error);
            setError('An error occurred while analyzing the code');
        } finally {
            setLoading(false);
        }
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
            {error && (
                <div className={`error ${colorMode}`}>
                    <p>{error}</p>
                </div>
            )}
            {explanation && !error && (
                <div className={`results ${colorMode}`}>
                    <div className="explanation">
                        <h4>AI Explanation:</h4>
                        <p>{explanation}</p>
                    </div>
                </div>
            )}
        </div>
    );
}