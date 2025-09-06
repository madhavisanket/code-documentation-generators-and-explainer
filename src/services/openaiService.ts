import OpenAI from 'openai';

export class OpenAIService {
    private openai: OpenAI;

    constructor() {
        this.openai = new OpenAI({
            apiKey: window?.ENV?.OPENAI_API_KEY || '',
            dangerouslyAllowBrowser: true
        });
    }

    async explainCode(code: string, language: string): Promise<string> {
        if (!window?.ENV?.OPENAI_API_KEY) {
            throw new Error('OpenAI API key is not configured');
        }

        try {
            const response = await this.openai.chat.completions.create({
                model: "gpt-3.5-turbo",
                messages: [
                    {
                        role: "system",
                        content: "You are a helpful programming assistant. Explain the following code clearly and concisely."
                    },
                    {
                        role: "user",
                        content: `Please explain this ${language} code:\n\n${code}`
                    }
                ],
                temperature: 0.7,
                max_tokens: 500
            });

            return response.choices[0].message.content || 'No explanation available';
        } catch (error) {
            console.error('OpenAI API Error:', error);
            throw error;
        }
    }
}