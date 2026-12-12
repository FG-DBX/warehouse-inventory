import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import {BackHandler} from 'react-native';

export type RouteName =
  | 'login'
  | 'clerkHome'
  | 'adminHome'
  | 'receipt'
  | 'issue'
  | 'stock'
  | 'movements'
  | 'alerts'
  | 'products'
  | 'warehouses'
  | 'users'
  | 'threshold';

export interface RouteParams {
  productId?: string;
  mode?: 'movements' | 'journal';
}

export interface Route {
  name: RouteName;
  params?: RouteParams;
}

interface NavContextValue {
  route: Route;
  depth: number;
  go: (name: RouteName, params?: RouteParams) => void;
  back: () => void;
  reset: (name: RouteName, params?: RouteParams) => void;
}

const NavContext = createContext<NavContextValue | null>(null);

export function NavProvider({children}: {children: React.ReactNode}) {
  const [stack, setStack] = useState<Route[]>([{name: 'login'}]);

  const go = useCallback((name: RouteName, params?: RouteParams) => {
    setStack(prev => [...prev, {name, params}]);
  }, []);

  const back = useCallback(() => {
    setStack(prev => (prev.length > 1 ? prev.slice(0, -1) : prev));
  }, []);

  const reset = useCallback((name: RouteName, params?: RouteParams) => {
    setStack([{name, params}]);
  }, []);

  const stackRef = useRef<Route[]>(stack);
  stackRef.current = stack;

  useEffect(() => {
    const sub = BackHandler.addEventListener('hardwareBackPress', () => {
      if (stackRef.current.length > 1) {
        setStack(prev => prev.slice(0, -1));
        return true;
      }
      return false;
    });
    return () => sub.remove();
  }, []);

  const value = useMemo<NavContextValue>(
    () => ({
      route: stack[stack.length - 1],
      depth: stack.length,
      go,
      back,
      reset,
    }),
    [stack, go, back, reset],
  );

  return <NavContext.Provider value={value}>{children}</NavContext.Provider>;
}

export function useNav(): NavContextValue {
  const ctx = useContext(NavContext);
  if (!ctx) {
    throw new Error('useNav must be used inside NavProvider');
  }
  return ctx;
}
