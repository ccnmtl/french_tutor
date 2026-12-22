import js from '@eslint/js';
import security from 'eslint-plugin-security';
import globals from 'globals';

export default [
    js.configs.recommended,
    security.configs.recommended,
    {
        files: ['**/*.js'],

        languageOptions: {
            ecmaVersion: 'latest',
            sourceType: 'script',
            globals: {
                ...globals.browser,
                FileExtract: 'readonly',
                JSZip: 'readonly',
            },
        },

        rules: {
            indent: ['error', 4],
            'linebreak-style': ['error', 'unix'],

            'no-unused-vars': ['error', {
                vars: 'all',
                args: 'none',
            }],

            quotes: ['error', 'single'],
            semi: ['error', 'always'],

            // Template literals hold the tutor prompts; exempt until they
            // move server-side.
            'max-len': [2, {
                code: 80,
                tabWidth: 4,
                ignoreUrls: true,
                ignoreTemplateLiterals: true,
            }],

            'space-before-function-paren': ['error', 'never'],
            'space-in-parens': ['error', 'never'],
            'no-trailing-spaces': ['error'],

            'key-spacing': ['error', {
                beforeColon: false,
            }],

            'func-call-spacing': ['error', 'never'],
            'security/detect-buffer-noassert': 1,
            'security/detect-child-process': 1,
            'security/detect-disable-mustache-escape': 1,
            'security/detect-eval-with-expression': 1,
            'security/detect-new-buffer': 1,
            'security/detect-no-csrf-before-method-override': 1,
            'security/detect-non-literal-fs-filename': 1,
            'security/detect-non-literal-regexp': 1,
            'security/detect-non-literal-require': 0,
            'security/detect-object-injection': 0,
            'security/detect-possible-timing-attacks': 1,
            'security/detect-pseudoRandomBytes': 1,
            'security/detect-unsafe-regex': 1,
        },
    },
];
