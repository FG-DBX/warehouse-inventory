import React from 'react';
import {StatusBar} from 'react-native';
import {SafeAreaProvider} from 'react-native-safe-area-context';
import {Provider} from 'react-redux';
import {store} from './src/store/store';
import {ToastProvider} from './src/store/toast';
import {NavProvider, useNav} from './src/nav/navigation';
import LoginScreen from './src/screens/LoginScreen';
import HomeScreen from './src/screens/HomeScreen';
import ReceiptScreen from './src/screens/ReceiptScreen';
import IssueScreen from './src/screens/IssueScreen';
import StockScreen from './src/screens/StockScreen';
import MovementsScreen from './src/screens/MovementsScreen';
import AlertsScreen from './src/screens/AlertsScreen';
import ProductsScreen from './src/screens/ProductsScreen';
import WarehousesScreen from './src/screens/WarehousesScreen';
import UsersScreen from './src/screens/UsersScreen';
import ThresholdScreen from './src/screens/ThresholdScreen';

function Router() {
  const {route} = useNav();

  switch (route.name) {
    case 'clerkHome':
    case 'adminHome':
      return <HomeScreen />;
    case 'receipt':
      return <ReceiptScreen />;
    case 'issue':
      return <IssueScreen />;
    case 'stock':
      return <StockScreen />;
    case 'movements':
      return <MovementsScreen mode={route.params?.mode ?? 'movements'} />;
    case 'alerts':
      return <AlertsScreen />;
    case 'products':
      return <ProductsScreen />;
    case 'warehouses':
      return <WarehousesScreen />;
    case 'users':
      return <UsersScreen />;
    case 'threshold':
      return <ThresholdScreen productId={route.params?.productId} />;
    case 'login':
    default:
      return <LoginScreen />;
  }
}

export default function App() {
  return (
    <Provider store={store}>
      <SafeAreaProvider>
        <ToastProvider>
          <NavProvider>
            <StatusBar barStyle="light-content" />
            <Router />
          </NavProvider>
        </ToastProvider>
      </SafeAreaProvider>
    </Provider>
  );
}
