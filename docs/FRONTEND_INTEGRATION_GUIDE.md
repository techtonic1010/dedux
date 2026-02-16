# DEDUX Frontend Integration Guidelines

## 🎯 Overview

This guide provides **specific guidelines** for building the frontend to consume the DEDUX backend APIs.

---

## 📐 Architecture Decision

### **Recommended: React + TypeScript**

**Why?**
- Type safety with TypeScript matches Pydantic backend
- Component reusability for forms
- Large ecosystem for form libraries
- Easy state management
- Good mobile support

**Alternatives:**
- Vue 3 + TypeScript (similar benefits)
- Next.js (if you need SSR)
- React Native (for mobile app)

---

## 🗂️ Recommended Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── common/
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Select.tsx
│   │   │   ├── Card.tsx
│   │   │   ├── Stepper.tsx
│   │   │   └── ProgressBar.tsx
│   │   │
│   │   ├── income/
│   │   │   ├── IncomeForm.tsx
│   │   │   ├── SalarySection.tsx
│   │   │   ├── HousePropertySection.tsx
│   │   │   ├── CapitalGainsSection.tsx
│   │   │   └── OtherIncomeSection.tsx
│   │   │
│   │   ├── deductions/
│   │   │   ├── DeductionsForm.tsx
│   │   │   ├── Section80C.tsx
│   │   │   ├── Section80D.tsx
│   │   │   ├── HousePropertyDeduction.tsx
│   │   │   └── OtherDeductions.tsx
│   │   │
│   │   ├── advisory/
│   │   │   ├── BaseQuestionsForm.tsx
│   │   │   ├── StrategyScoreCard.tsx
│   │   │   ├── StrategyComparison.tsx
│   │   │   ├── AdaptiveQuestions.tsx
│   │   │   └── RecommendationCard.tsx
│   │   │
│   │   └── tax/
│   │       ├── TaxResults.tsx
│   │       ├── RegimeComparison.tsx
│   │       ├── TaxBreakdown.tsx
│   │       └── TaxSlabVisualization.tsx
│   │
│   ├── pages/
│   │   ├── HomePage.tsx
│   │   ├── IncomeDisclosure.tsx
│   │   ├── DeductionsPage.tsx
│   │   ├── AdvisoryFlow.tsx
│   │   ├── TaxCalculation.tsx
│   │   └── ResultsPage.tsx
│   │
│   ├── services/
│   │   ├── api.ts                    # Axios client
│   │   ├── incomeService.ts
│   │   ├── deductionsService.ts
│   │   ├── strategyService.ts
│   │   ├── recommendationService.ts
│   │   └── taxService.ts
│   │
│   ├── hooks/
│   │   ├── useForm.ts
│   │   ├── useMultiStepForm.ts
│   │   ├── useLocalStorage.ts
│   │   └── useAPI.ts
│   │
│   ├── types/
│   │   ├── income.types.ts
│   │   ├── deductions.types.ts
│   │   ├── strategy.types.ts
│   │   └── tax.types.ts
│   │
│   ├── context/
│   │   ├── UserDataContext.tsx
│   │   ├── FormProgressContext.tsx
│   │   └── AuthContext.tsx
│   │
│   ├── utils/
│   │   ├── validation.ts
│   │   ├── formatting.ts
│   │   └── calculations.ts
│   │
│   └── App.tsx
│
├── public/
├── package.json
└── tsconfig.json
```

---

## 🔌 API Service Layer

### **Create Type-Safe API Client**

**File: `src/services/api.ts`**
```typescript
import axios, { AxiosInstance, AxiosResponse } from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class APIClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 30000, // ML scoring can take time
    });

    // Request interceptor (add auth token later)
    this.client.interceptors.request.use(
      (config) => {
        // Add JWT token when implemented
        // const token = localStorage.getItem('token');
        // if (token) config.headers.Authorization = `Bearer ${token}`;
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        const message = error.response?.data?.message || 'Something went wrong';
        // Handle errors globally
        console.error('API Error:', message);
        return Promise.reject(error);
      }
    );
  }

  async get<T>(url: string): Promise<T> {
    const response: AxiosResponse<T> = await this.client.get(url);
    return response.data;
  }

  async post<T>(url: string, data: any): Promise<T> {
    const response: AxiosResponse<T> = await this.client.post(url, data);
    return response.data;
  }
}

export default new APIClient();
```

---

## 📝 Type Definitions

### **File: `src/types/strategy.types.ts`**
```typescript
export interface BaseQuestions {
  user_id: string;
  financial_year: string;
  age: number;
  gross_total_income: number;
  tax_paid_last_year: number;
  total_investments: number;
  equity_investments: number;
  debt_investments: number;
  owns_house: boolean;
  has_rental_property: boolean;
  salaried: boolean;
  business_income: number;
  has_dependents: boolean;
  medical_expenses: number;
  donated_to_charity: boolean;
}

export interface StrategyScore {
  strategy_id: string;
  strategy_name: string;
  score: number;
  rank: number;
  category: string;
  estimated_savings_min: number;
  estimated_savings_max: number;
}

export interface ScoringResponse {
  status: string;
  message: string;
  data: {
    user_id: string;
    all_strategies: StrategyScore[];
    top_strategies: StrategyScore[];
    filtered_count: number;
    threshold_used: number;
  };
  next_step: string;
}

export interface AdaptiveQuestion {
  question_id: string;
  question_text: string;
  question_type: 'yes_no' | 'number' | 'choice';
  options?: string[];
  validation?: any;
}

export interface Recommendation {
  strategy_id: string;
  strategy_name: string;
  short_description: string;
  detailed_explanation: string;
  estimated_savings_min: number;
  estimated_savings_typical: number;
  estimated_savings_max: number;
  implementation_steps: {
    step_number: number;
    action: string;
    timeline: string;
    priority: 'HIGH' | 'MEDIUM' | 'LOW';
  }[];
  requirements: string[];
  risks_and_warnings: string[];
  documentation_needed: string[];
  timeline: string;
  complexity: 'EASY' | 'MEDIUM' | 'COMPLEX';
  legal_validity: string;
  confidence_score: number;
}
```

---

## 🎨 Component Examples

### **Strategy Score Card Component**

**File: `src/components/advisory/StrategyScoreCard.tsx`**
```typescript
import React from 'react';
import { StrategyScore } from '../../types/strategy.types';

interface Props {
  strategy: StrategyScore;
  selected: boolean;
  onSelect: (strategyId: string) => void;
}

export const StrategyScoreCard: React.FC<Props> = ({ strategy, selected, onSelect }) => {
  const scoreColor = strategy.score >= 0.4 ? 'green' : strategy.score >= 0.2 ? 'yellow' : 'orange';
  const scorePercentage = (strategy.score * 100).toFixed(1);

  return (
    <div 
      className={`strategy-card ${selected ? 'selected' : ''}`}
      onClick={() => onSelect(strategy.strategy_id)}
    >
      <div className="rank">#{strategy.rank}</div>
      
      <h3>{strategy.strategy_name}</h3>
      
      <div className="score-display">
        <div className="progress-bar">
          <div 
            className="progress-fill"
            style={{ width: `${scorePercentage}%`, backgroundColor: scoreColor }}
          />
        </div>
        <span className="score-text">{scorePercentage}% Match</span>
      </div>
      
      <div className="savings-estimate">
        <span className="label">Potential Savings:</span>
        <span className="amount">
          ₹{strategy.estimated_savings_min.toLocaleString('en-IN')} - 
          ₹{strategy.estimated_savings_max.toLocaleString('en-IN')}
        </span>
      </div>
      
      <span className="category-badge">{strategy.category}</span>
    </div>
  );
};
```

### **Multi-Step Form Hook**

**File: `src/hooks/useMultiStepForm.ts`**
```typescript
import { useState, useCallback } from 'react';

export const useMultiStepForm = <T extends Record<string, any>>(
  steps: string[],
  initialData: T,
  onComplete: (data: T) => void
) => {
  const [currentStep, setCurrentStep] = useState(0);
  const [formData, setFormData] = useState<T>(initialData);

  const updateFormData = useCallback((stepData: Partial<T>) => {
    setFormData(prev => ({ ...prev, ...stepData }));
  }, []);

  const nextStep = useCallback(() => {
    if (currentStep < steps.length - 1) {
      setCurrentStep(prev => prev + 1);
    } else {
      onComplete(formData);
    }
  }, [currentStep, steps.length, formData, onComplete]);

  const prevStep = useCallback(() => {
    if (currentStep > 0) {
      setCurrentStep(prev => prev - 1);
    }
  }, [currentStep]);

  const goToStep = useCallback((step: number) => {
    if (step >= 0 && step < steps.length) {
      setCurrentStep(step);
    }
  }, [steps.length]);

  return {
    currentStep,
    totalSteps: steps.length,
    stepName: steps[currentStep],
    formData,
    updateFormData,
    nextStep,
    prevStep,
    goToStep,
    isFirstStep: currentStep === 0,
    isLastStep: currentStep === steps.length - 1,
    progress: ((currentStep + 1) / steps.length) * 100,
  };
};
```

---

## 🔄 State Management Pattern

### **Option 1: Context API (Recommended for this project)**

**File: `src/context/UserDataContext.tsx`**
```typescript
import React, { createContext, useContext, useState, ReactNode } from 'react';

interface UserData {
  userId: string;
  income: any;
  deductions: any;
  strategies: any;
  recommendations: any;
  tax: any;
}

interface UserDataContextType {
  userData: UserData;
  updateIncome: (income: any) => void;
  updateDeductions: (deductions: any) => void;
  updateStrategies: (strategies: any) => void;
  updateRecommendations: (recommendations: any) => void;
  updateTax: (tax: any) => void;
  clearData: () => void;
}

const UserDataContext = createContext<UserDataContextType | undefined>(undefined);

export const UserDataProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [userData, setUserData] = useState<UserData>({
    userId: '',
    income: null,
    deductions: null,
    strategies: null,
    recommendations: null,
    tax: null,
  });

  const updateIncome = (income: any) => {
    setUserData(prev => ({ ...prev, income }));
    localStorage.setItem('dedux_income', JSON.stringify(income));
  };

  const updateDeductions = (deductions: any) => {
    setUserData(prev => ({ ...prev, deductions }));
    localStorage.setItem('dedux_deductions', JSON.stringify(deductions));
  };

  // ... similar for other updates

  const clearData = () => {
    setUserData({
      userId: '',
      income: null,
      deductions: null,
      strategies: null,
      recommendations: null,
      tax: null,
    });
    localStorage.clear();
  };

  return (
    <UserDataContext.Provider value={{
      userData,
      updateIncome,
      updateDeductions,
      updateStrategies,
      updateRecommendations,
      updateTax,
      clearData,
    }}>
      {children}
    </UserDataContext.Provider>
  );
};

export const useUserData = () => {
  const context = useContext(UserDataContext);
  if (!context) {
    throw new Error('useUserData must be used within UserDataProvider');
  }
  return context;
};
```

---

## 🎯 Key UX Patterns

### **1. Smart Form Validation**
```typescript
// Real-time validation with debounce
const useFormValidation = (value: any, validator: (v: any) => string | null, delay = 500) => {
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const timer = setTimeout(() => {
      setError(validator(value));
    }, delay);

    return () => clearTimeout(timer);
  }, [value, validator, delay]);

  return error;
};
```

### **2. Loading States**
```typescript
const [loading, setLoading] = useState(false);
const [progress, setProgress] = useState(0);

// For ML scoring (takes 2-5 seconds)
const messages = [
  "Loading ML models...",
  "Analyzing your financial profile...",
  "Scoring strategies...",
  "Ranking recommendations..."
];

// Show progressive messages
useEffect(() => {
  if (loading) {
    let index = 0;
    const interval = setInterval(() => {
      setProgress(prev => Math.min(prev + 25, 90));
      setMessage(messages[index]);
      index = (index + 1) % messages.length;
    }, 1500);
    return () => clearInterval(interval);
  }
}, [loading]);
```

### **3. Save Draft Feature**
```typescript
// Auto-save every 30 seconds
useEffect(() => {
  const interval = setInterval(() => {
    if (isDirty) {
      localStorage.setItem('draft', JSON.stringify(formData));
      showToast('Draft saved');
    }
  }, 30000);

  return () => clearInterval(interval);
}, [formData, isDirty]);

// Restore on mount
useEffect(() => {
  const draft = localStorage.getItem('draft');
  if (draft && confirm('Resume where you left off?')) {
    setFormData(JSON.parse(draft));
  }
}, []);
```

---

## 📱 Mobile Responsiveness

### **Responsive Design Guidelines**

```css
/* Desktop: Side-by-side comparison */
@media (min-width: 768px) {
  .regime-comparison {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2rem;
  }
}

/* Mobile: Stacked cards */
@media (max-width: 767px) {
  .regime-comparison {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  /* One section at a time */
  .form-section {
    padding: 1rem;
  }

  /* Bottom sheet for details */
  .recommendation-details {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    max-height: 80vh;
    overflow-y: auto;
  }
}
```

---

## 🚀 Performance Optimization

### **1. Code Splitting**
```typescript
// Lazy load heavy components
const AdvisoryFlow = lazy(() => import('./pages/AdvisoryFlow'));
const TaxCalculation = lazy(() => import('./pages/TaxCalculation'));

<Suspense fallback={<Spinner />}>
  <Route path="/advisory" element={<AdvisoryFlow />} />
</Suspense>
```

### **2. Memoization**
```typescript
// Expensive calculations
const taxBreakdown = useMemo(() => {
  return calculateTaxBreakdown(income, deductions);
}, [income, deductions]);

// Strategy comparison
const comparisonData = useMemo(() => {
  return strategies.map(s => ({
    ...s,
    score: (s.score * 100).toFixed(1),
    savings: formatCurrency(s.estimated_savings_typical)
  }));
}, [strategies]);
```

### **3. Virtual Scrolling**
```typescript
// For long lists (43 deductions)
import { FixedSizeList } from 'react-window';

<FixedSizeList
  height={600}
  itemCount={deductions.length}
  itemSize={80}
  width="100%"
>
  {({ index, style }) => (
    <div style={style}>
      <DeductionRow deduction={deductions[index]} />
    </div>
  )}
</FixedSizeList>
```

---

## 🎨 UI Library Recommendations

### **Option 1: Material-UI (MUI)**
```bash
npm install @mui/material @emotion/react @emotion/styled
```
**Pros:** Complete component library, good forms, professional look

### **Option 2: Ant Design**
```bash
npm install antd
```
**Pros:** Excellent form components, built-in validation, data tables

### **Option 3: Chakra UI**
```bash
npm install @chakra-ui/react @emotion/react @emotion/styled framer-motion
```
**Pros:** Simple, accessible, good theming

---

## 📊 Visualization Libraries

### **For Tax Breakdown Charts**
```bash
npm install recharts
# OR
npm install chart.js react-chartjs-2
```

Example:
```typescript
import { PieChart, Pie, Cell, ResponsiveContainer } from 'recharts';

const data = [
  { name: '80C', value: 150000 },
  { name: '80D', value: 35000 },
  { name: '80CCD1B', value: 50000 },
  { name: 'House Property', value: 146000 },
];

<ResponsiveContainer width="100%" height={300}>
  <PieChart>
    <Pie data={data} dataKey="value" nameKey="name" fill="#8884d8" label />
  </PieChart>
</ResponsiveContainer>
```

---

## ✅ Testing Strategy

### **1. Unit Tests (Jest + React Testing Library)**
```typescript
import { render, screen, fireEvent } from '@testing-library/react';
import { StrategyScoreCard } from './StrategyScoreCard';

test('displays strategy score correctly', () => {
  const strategy = {
    strategy_id: 'test',
    strategy_name: 'Test Strategy',
    score: 0.486,
    rank: 1,
    // ...
  };

  render(<StrategyScoreCard strategy={strategy} />);
  
  expect(screen.getByText('48.6% Match')).toBeInTheDocument();
});
```

### **2. API Integration Tests**
```typescript
import { rest } from 'msw';
import { setupServer } from 'msw/node';

const server = setupServer(
  rest.post('http://localhost:8000/api/strategies/filter', (req, res, ctx) => {
    return res(ctx.json({ status: 'success', data: mockScores }));
  })
);

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());
```

---

## 🎯 Priority Implementation Order

### **Week 1: Setup & Basic Flow**
1. ✅ Create React + TypeScript project
2. ✅ Set up routing (React Router)
3. ✅ Create API service layer
4. ✅ Implement type definitions
5. ✅ Test health check endpoint

### **Week 2: Tax Calculator**
1. ✅ Income disclosure form (4 sections)
2. ✅ Deductions form (43 questions with skip logic)
3. ✅ Tax results display (old vs new comparison)
4. ✅ Integrate with backend APIs

### **Week 3: CA Advisory**
1. ✅ Base questions form (14 questions)
2. ✅ Strategy score cards (display 17 strategies)
3. ✅ Adaptive questions flow
4. ✅ Recommendations display

### **Week 4: Polish**
1. ✅ Loading states & error handling
2. ✅ Form validation & auto-save
3. ✅ Mobile responsive design
4. ✅ PDF export buttons (prepare for backend)

---

## 📦 Essential npm Packages

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "axios": "^1.6.0",
    "react-hook-form": "^7.48.0",
    "zod": "^3.22.0",
    "@hookform/resolvers": "^3.3.2",
    "recharts": "^2.10.0",
    "@mui/material": "^5.14.0",
    "@emotion/react": "^11.11.0",
    "@emotion/styled": "^11.11.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "typescript": "^5.2.0",
    "vite": "^5.0.0",
    "@vitejs/plugin-react": "^4.2.0"
  }
}
```

---

## 🎉 Summary

You now have:
- ✅ **Complete backend APIs** (18 endpoints ready)
- ✅ **Frontend architecture** (folder structure, patterns)
- ✅ **Type definitions** (TypeScript interfaces)
- ✅ **Component examples** (reusable patterns)
- ✅ **State management** (Context API)
- ✅ **API integration** (services layer)
- ✅ **UX patterns** (loading, validation, auto-save)
- ✅ **Implementation roadmap** (4-week plan)

**Next step: Create React project and start with Tax Calculator UI!**
