import React, {
  createContext,
  useCallback,
  useContext,
  useRef,
  useState,
} from 'react';
import {Animated, StyleSheet, Text, View} from 'react-native';
import {colors, font, radius, space} from '../theme';

type Tone = 'success' | 'error' | 'info';

interface ToastContextValue {
  show: (text: string, tone?: Tone) => void;
}

const ToastContext = createContext<ToastContextValue>({show: () => {}});

export function ToastProvider({children}: {children: React.ReactNode}) {
  const [message, setMessage] = useState<{text: string; tone: Tone} | null>(null);
  const opacity = useRef(new Animated.Value(0)).current;
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const show = useCallback(
    (text: string, tone: Tone = 'info') => {
      if (timer.current) {
        clearTimeout(timer.current);
      }
      setMessage({text, tone});
      Animated.timing(opacity, {
        toValue: 1,
        duration: 140,
        useNativeDriver: true,
      }).start();
      timer.current = setTimeout(() => {
        Animated.timing(opacity, {
          toValue: 0,
          duration: 180,
          useNativeDriver: true,
        }).start(() => setMessage(null));
      }, 2600);
    },
    [opacity],
  );

  const toneStyle =
    message?.tone === 'success'
      ? styles.success
      : message?.tone === 'error'
        ? styles.error
        : styles.info;

  return (
    <ToastContext.Provider value={{show}}>
      <View style={styles.root}>
        {children}
        {message ? (
          <Animated.View
            pointerEvents="none"
            style={[styles.toast, toneStyle, {opacity}]}>
            <Text style={styles.text}>{message.text}</Text>
          </Animated.View>
        ) : null}
      </View>
    </ToastContext.Provider>
  );
}

export const useToast = () => useContext(ToastContext);

const styles = StyleSheet.create({
  root: {flex: 1},
  toast: {
    position: 'absolute',
    left: space.lg,
    right: space.lg,
    bottom: 28,
    paddingHorizontal: space.lg,
    paddingVertical: space.md,
    borderRadius: radius.control,
    borderWidth: 1,
  },
  success: {backgroundColor: colors.success, borderColor: '#4F9156'},
  error: {backgroundColor: colors.danger, borderColor: '#A34A4A'},
  info: {backgroundColor: '#243447', borderColor: '#3A5375'},
  text: {color: colors.white, fontSize: font.small, lineHeight: 18},
});
