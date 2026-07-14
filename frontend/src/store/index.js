// C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\frontend\src\store\index.js

import { configureStore } from '@reduxjs/toolkit';
import formReducer from './formSlice';

export const store = configureStore({
  reducer: {
    form: formReducer
  }
});
