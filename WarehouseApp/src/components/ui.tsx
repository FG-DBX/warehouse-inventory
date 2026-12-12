import React, {useState} from 'react';
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Modal,
  Platform,
  Pressable,
  ScrollView,
  StyleProp,
  StyleSheet,
  Text,
  TextInput,
  TextInputProps,
  View,
  ViewStyle,
} from 'react-native';
import {SafeAreaView} from 'react-native-safe-area-context';
import {colors, font, radius, space} from '../theme';

/* ----------------------------- 容器 ----------------------------- */

export function Screen({children}: {children: React.ReactNode}) {
  return (
    <SafeAreaView style={styles.screen} edges={['top', 'left', 'right']}>
      {children}
    </SafeAreaView>
  );
}

export function Body({
  children,
  gap = space.md,
}: {
  children: React.ReactNode;
  gap?: number;
}) {
  return (
    <KeyboardAvoidingView
      style={styles.flex}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
      <ScrollView
        style={styles.flex}
        contentContainerStyle={[styles.body, {gap}]}
        keyboardShouldPersistTaps="handled"
        keyboardDismissMode="on-drag">
        {children}
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

export function Header({
  title,
  titleZh,
  onBack,
  right,
}: {
  title: string;
  titleZh?: string;
  onBack?: () => void;
  right?: React.ReactNode;
}) {
  return (
    <View style={styles.header}>
      <View style={styles.headerSide}>
        {onBack ? (
          <Pressable
            onPress={onBack}
            hitSlop={12}
            style={({pressed}) => [styles.backBtn, pressed && styles.pressed]}>
            <Text style={styles.backIcon}>←</Text>
          </Pressable>
        ) : null}
      </View>
      <View style={styles.headerTitleWrap}>
        <Text style={styles.headerTitle} numberOfLines={1}>
          {title}
        </Text>
        {titleZh ? <Text style={styles.headerTitleZh}>{titleZh}</Text> : null}
      </View>
      <View style={[styles.headerSide, styles.headerSideRight]}>{right}</View>
    </View>
  );
}

export function Card({
  children,
  style,
  tone,
}: {
  children: React.ReactNode;
  style?: StyleProp<ViewStyle>;
  tone?: 'default' | 'success' | 'danger' | 'warning' | 'primary';
}) {
  const toneStyle =
    tone === 'success'
      ? styles.cardSuccess
      : tone === 'danger'
        ? styles.cardDanger
        : tone === 'warning'
          ? styles.cardWarning
          : tone === 'primary'
            ? styles.cardPrimary
            : null;
  return <View style={[styles.card, toneStyle, style]}>{children}</View>;
}

export function Divider() {
  return <View style={styles.divider} />;
}

export function Hint({ru, zh}: {ru: string; zh?: string}) {
  return (
    <Text style={styles.hint}>
      {ru}
      {zh ? <Text style={styles.hintZh}> / {zh}</Text> : null}
    </Text>
  );
}

/* ------------------------------- 文本 ------------------------------- */

export function Label({
  ru,
  zh,
  required,
}: {
  ru: string;
  zh?: string;
  required?: boolean;
}) {
  return (
    <Text style={styles.label}>
      {ru}
      {required ? <Text style={styles.required}> *</Text> : null}
      {zh ? (
        <Text style={styles.labelZh}>
          {' '}
          / {zh}
          {required ? <Text style={styles.required}> *</Text> : null}
        </Text>
      ) : null}
    </Text>
  );
}

export function BiText({
  ru,
  zh,
  style,
}: {
  ru: string;
  zh?: string;
  style?: StyleProp<any>;
}) {
  return (
    <Text style={style}>
      {ru}
      {zh ? <Text style={styles.inlineZh}> / {zh}</Text> : null}
    </Text>
  );
}

/* ------------------------------- 输入 ------------------------------- */

interface FieldProps extends Omit<TextInputProps, 'style'> {
  labelRu: string;
  labelZh?: string;
  required?: boolean;
  hint?: string;
}

export function Field({labelRu, labelZh, required, hint, ...rest}: FieldProps) {
  const [focused, setFocused] = useState(false);
  return (
    <View style={styles.fieldWrap}>
      <Label ru={labelRu} zh={labelZh} required={required} />
      <TextInput
        {...rest}
        placeholderTextColor={colors.textFaint}
        style={[styles.input, rest.multiline && styles.inputMultiline, focused && styles.inputFocused]}
        onFocus={e => {
          setFocused(true);
          rest.onFocus?.(e);
        }}
        onBlur={e => {
          setFocused(false);
          rest.onBlur?.(e);
        }}
      />
      {hint ? <Text style={styles.fieldHint}>{hint}</Text> : null}
    </View>
  );
}

export interface Option {
  value: string;
  label: string;
  zh?: string;
}

export function Select({
  labelRu,
  labelZh,
  required,
  value,
  placeholder,
  options,
  onChange,
  emptyText,
}: {
  labelRu: string;
  labelZh?: string;
  required?: boolean;
  value?: string | null;
  placeholder: string;
  options: Option[];
  onChange: (value: string) => void;
  emptyText?: string;
}) {
  const [open, setOpen] = useState(false);
  const selected = options.find(o => o.value === value);

  return (
    <View style={styles.fieldWrap}>
      <Label ru={labelRu} zh={labelZh} required={required} />
      <Pressable
        onPress={() => setOpen(true)}
        style={({pressed}) => [styles.input, styles.select, pressed && styles.pressed]}>
        <Text
          style={selected ? styles.selectValue : styles.selectPlaceholder}
          numberOfLines={1}>
          {selected ? selected.label : placeholder}
        </Text>
        <Text style={styles.selectChevron}>▾</Text>
      </Pressable>

      <Modal
        visible={open}
        transparent
        animationType="fade"
        onRequestClose={() => setOpen(false)}>
        <Pressable style={styles.backdrop} onPress={() => setOpen(false)}>
          <Pressable style={styles.sheet} onPress={() => {}}>
            <Text style={styles.sheetTitle}>
              {labelRu}
              <Text style={styles.labelZh}> / {labelZh ?? '选择'}</Text>
            </Text>
            {options.length === 0 ? (
              <Text style={styles.sheetEmpty}>{emptyText ?? 'Нет данных'}</Text>
            ) : (
              <ScrollView style={styles.sheetList}>
                {options.map(o => {
                  const active = o.value === value;
                  return (
                    <Pressable
                      key={o.value}
                      onPress={() => {
                        onChange(o.value);
                        setOpen(false);
                      }}
                      style={({pressed}) => [
                        styles.option,
                        active && styles.optionActive,
                        pressed && styles.pressed,
                      ]}>
                      <Text style={[styles.optionText, active && styles.optionTextActive]}>
                        {o.label}
                        {o.zh ? <Text style={styles.optionZh}> / {o.zh}</Text> : null}
                      </Text>
                      {active ? <Text style={styles.optionCheck}>✓</Text> : null}
                    </Pressable>
                  );
                })}
              </ScrollView>
            )}
          </Pressable>
        </Pressable>
      </Modal>
    </View>
  );
}

/* ------------------------------ 按钮 ------------------------------- */

export function Btn({
  title,
  titleZh,
  onPress,
  tone = 'primary',
  disabled,
  compact,
  style,
}: {
  title: string;
  titleZh?: string;
  onPress: () => void;
  tone?: 'primary' | 'success' | 'danger' | 'ghost';
  disabled?: boolean;
  compact?: boolean;
  style?: StyleProp<ViewStyle>;
}) {
  const toneStyle =
    tone === 'success'
      ? styles.btnSuccess
      : tone === 'danger'
        ? styles.btnDanger
        : tone === 'ghost'
          ? styles.btnGhost
          : styles.btnPrimary;
  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      style={({pressed}) => [
        styles.btn,
        toneStyle,
        compact && styles.btnCompact,
        style,
        pressed && !disabled && styles.pressed,
        disabled && styles.btnDisabled,
      ]}>
      <Text style={[styles.btnText, tone === 'ghost' && styles.btnTextGhost]}>
        {title}
        {titleZh ? <Text style={styles.btnTextZh}> / {titleZh}</Text> : null}
      </Text>
    </Pressable>
  );
}

export function LinkBtn({
  title,
  onPress,
  tone = 'default',
}: {
  title: string;
  onPress: () => void;
  tone?: 'default' | 'danger' | 'primary';
}) {
  return (
    <Pressable onPress={onPress} hitSlop={8}>
      {({pressed}) => (
        <Text
          style={[
            styles.linkBtn,
            tone === 'danger' && styles.linkDanger,
            tone === 'primary' && styles.linkPrimary,
            pressed && styles.pressed,
          ]}>
          {title}
        </Text>
      )}
    </Pressable>
  );
}

/* ------------------------------ 元素 ------------------------------- */

export function MenuRow({
  ru,
  zh,
  tone = 'primary',
  onPress,
  badge,
  icon,
}: {
  ru: string;
  zh: string;
  tone?: 'primary' | 'success' | 'danger' | 'warning';
  onPress: () => void;
  badge?: number;
  icon?: string;
}) {
  const toneStyle =
    tone === 'success'
      ? styles.menuSuccess
      : tone === 'danger'
        ? styles.menuDanger
        : tone === 'warning'
          ? styles.menuWarning
          : styles.menuPrimary;
  return (
    <Pressable
      onPress={onPress}
      style={({pressed}) => [styles.menuRow, toneStyle, pressed && styles.pressed]}>
      {icon ? <Text style={styles.menuIcon}>{icon}</Text> : null}
      <Text style={styles.menuText} numberOfLines={1}>
        {ru}
        <Text style={styles.menuZh}> / {zh}</Text>
      </Text>
      {typeof badge === 'number' && badge > 0 ? (
        <View style={styles.badge}>
          <Text style={styles.badgeText}>{badge}</Text>
        </View>
      ) : null}
    </Pressable>
  );
}

export function StatusChip({
  text,
  tone = 'default',
}: {
  text: string;
  tone?: 'default' | 'success' | 'danger' | 'warning' | 'primary';
}) {
  const toneStyle =
    tone === 'success'
      ? styles.chipSuccess
      : tone === 'danger'
        ? styles.chipDanger
        : tone === 'warning'
          ? styles.chipWarning
          : tone === 'primary'
            ? styles.chipPrimary
            : styles.chipDefault;
  return (
    <View style={[styles.chip, toneStyle]}>
      <Text style={styles.chipText}>{text}</Text>
    </View>
  );
}

export function EmptyState({ru, zh}: {ru: string; zh?: string}) {
  return (
    <View style={styles.empty}>
      <Text style={styles.emptyIcon}>◌</Text>
      <Text style={styles.emptyText}>
        {ru}
        {zh ? <Text style={styles.labelZh}> / {zh}</Text> : null}
      </Text>
    </View>
  );
}

export function Loading({text = 'Загрузка…'}: {text?: string}) {
  return (
    <View style={styles.loading}>
      <ActivityIndicator color={colors.primary} />
      <Text style={styles.loadingText}>{text}</Text>
    </View>
  );
}

export function ErrorBox({text, onRetry}: {text: string; onRetry?: () => void}) {
  return (
    <Card tone="danger" style={styles.errorBox}>
      <Text style={styles.errorText}>{text}</Text>
      {onRetry ? <LinkBtn title="Повторить / 重试" tone="primary" onPress={onRetry} /> : null}
    </Card>
  );
}

export function KeyValue({k, v}: {k: string; v: string}) {
  return (
    <View style={styles.kvRow}>
      <Text style={styles.kvKey}>{k}</Text>
      <Text style={styles.kvValue}>{v}</Text>
    </View>
  );
}

export function Sheet({
  visible,
  title,
  titleZh,
  onClose,
  children,
}: {
  visible: boolean;
  title: string;
  titleZh?: string;
  onClose: () => void;
  children: React.ReactNode;
}) {
  return (
    <Modal visible={visible} transparent animationType="fade" onRequestClose={onClose}>
      <View style={styles.sheetRoot}>
        <Pressable style={styles.sheetBackdrop} onPress={onClose} />
        <View style={styles.formSheet}>
          <View style={styles.formSheetHead}>
            <Text style={styles.sheetTitle}>
              {title}
              {titleZh ? <Text style={styles.labelZh}> / {titleZh}</Text> : null}
            </Text>
            <Pressable onPress={onClose} hitSlop={12}>
              <Text style={styles.sheetClose}>✕</Text>
            </Pressable>
          </View>
          <ScrollView
            style={styles.formSheetBody}
            contentContainerStyle={styles.formSheetContent}
            keyboardShouldPersistTaps="handled">
            {children}
          </ScrollView>
        </View>
      </View>
    </Modal>
  );
}


/* ------------------------------- 样式 ------------------------------- */

export const styles = StyleSheet.create({
  flex: {flex: 1},
  screen: {flex: 1, backgroundColor: colors.bg},
  body: {padding: space.lg, paddingBottom: 48},

  header: {
    height: 56,
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: space.sm,
    borderBottomWidth: StyleSheet.hairlineWidth,
    borderBottomColor: colors.borderSoft,
  },
  headerSide: {width: 56, justifyContent: 'center'},
  headerSideRight: {alignItems: 'flex-end'},
  headerTitleWrap: {flex: 1, alignItems: 'center'},
  headerTitle: {color: colors.text, fontSize: font.title, fontWeight: '600'},
  headerTitleZh: {color: colors.textFaint, fontSize: 10, marginTop: 1},
  backBtn: {
    width: 40,
    height: 40,
    borderRadius: 20,
    alignItems: 'center',
    justifyContent: 'center',
  },
  backIcon: {color: colors.text, fontSize: 22, marginTop: -2},

  card: {
    backgroundColor: colors.card,
    borderRadius: radius.card,
    borderWidth: 1,
    borderColor: colors.border,
    padding: space.md,
    gap: space.sm,
  },
  cardSuccess: {backgroundColor: colors.successSoft, borderColor: '#3C6B41'},
  cardDanger: {backgroundColor: colors.dangerSoft, borderColor: '#6B3434'},
  cardWarning: {backgroundColor: colors.warningSoft, borderColor: '#6B4A18'},
  cardPrimary: {backgroundColor: colors.primarySoft, borderColor: '#33496A'},
  divider: {height: StyleSheet.hairlineWidth, backgroundColor: colors.divider},

  label: {color: colors.textDim, fontSize: font.small, marginBottom: 6},
  labelZh: {color: colors.textFaint, fontSize: font.tiny},
  required: {color: colors.dangerText},
  inlineZh: {color: colors.textFaint},

  fieldWrap: {gap: 2},
  input: {
    backgroundColor: colors.cardAlt,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: radius.control,
    paddingHorizontal: space.md,
    paddingVertical: 11,
    color: colors.text,
    fontSize: font.body,
  },
  inputMultiline: {minHeight: 72, textAlignVertical: 'top'},
  inputFocused: {borderColor: colors.primary},
  fieldHint: {color: colors.textFaint, fontSize: font.tiny, marginTop: 4},

  select: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between'},
  selectValue: {color: colors.text, fontSize: font.body, flex: 1},
  selectPlaceholder: {color: colors.textFaint, fontSize: font.body, flex: 1},
  selectChevron: {color: colors.textDim, fontSize: 12, marginLeft: 8},

  backdrop: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.6)',
    justifyContent: 'flex-end',
  },
  sheet: {
    backgroundColor: colors.bgElevated,
    borderTopLeftRadius: 16,
    borderTopRightRadius: 16,
    borderWidth: 1,
    borderColor: colors.border,
    padding: space.lg,
    paddingBottom: 28,
    gap: space.sm,
    maxHeight: '70%',
  },
  sheetTitle: {color: colors.text, fontSize: font.title, fontWeight: '600', marginBottom: 4},
  sheetList: {maxHeight: 380},
  sheetEmpty: {color: colors.textFaint, paddingVertical: space.lg},
  option: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: 14,
    paddingHorizontal: space.md,
    borderRadius: radius.control,
    borderWidth: 1,
    borderColor: 'transparent',
    marginBottom: 6,
    backgroundColor: colors.card,
  },
  optionActive: {borderColor: colors.primary, backgroundColor: colors.primarySoft},
  optionText: {color: colors.text, fontSize: font.body, flex: 1},
  optionTextActive: {fontWeight: '600'},
  optionZh: {color: colors.textFaint, fontSize: font.tiny},
  optionCheck: {color: colors.successText, fontSize: 15},

  btn: {
    height: 48,
    borderRadius: radius.control,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: space.lg,
  },
  btnCompact: {height: 38, borderRadius: radius.chip},
  btnPrimary: {backgroundColor: colors.primary},
  btnSuccess: {backgroundColor: colors.success},
  btnDanger: {backgroundColor: colors.danger},
  btnGhost: {
    backgroundColor: 'transparent',
    borderWidth: 1,
    borderColor: colors.border,
  },
  btnDisabled: {opacity: 0.45},
  btnText: {color: colors.white, fontSize: font.body, fontWeight: '600'},
  btnTextGhost: {color: colors.textDim},
  btnTextZh: {color: 'rgba(255,255,255,0.6)', fontSize: font.tiny, fontWeight: '400'},
  pressed: {opacity: 0.7},

  linkBtn: {color: colors.textDim, fontSize: font.small},
  linkDanger: {color: colors.dangerText},
  linkPrimary: {color: '#8FAFE0'},

  menuRow: {
    minHeight: 52,
    borderRadius: radius.control,
    borderWidth: 1,
    paddingHorizontal: space.md,
    flexDirection: 'row',
    alignItems: 'center',
    gap: space.sm,
  },
  menuPrimary: {backgroundColor: colors.primarySoft, borderColor: '#33496A'},
  menuSuccess: {backgroundColor: colors.successSoft, borderColor: '#3C6B41'},
  menuDanger: {backgroundColor: colors.dangerSoft, borderColor: '#6B3434'},
  menuWarning: {backgroundColor: colors.warningSoft, borderColor: '#6B4A18'},
  menuIcon: {fontSize: 14, color: colors.textDim},
  menuText: {color: colors.text, fontSize: font.body, flex: 1},
  menuZh: {color: colors.textFaint, fontSize: font.tiny},

  badge: {
    minWidth: 22,
    height: 22,
    borderRadius: 11,
    backgroundColor: colors.danger,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 6,
  },
  badgeText: {color: colors.white, fontSize: font.tiny, fontWeight: '700'},

  chip: {borderRadius: radius.pill, paddingHorizontal: 10, paddingVertical: 4, borderWidth: 1},
  chipDefault: {backgroundColor: colors.cardAlt, borderColor: colors.border},
  chipSuccess: {backgroundColor: colors.successSoft, borderColor: '#3C6B41'},
  chipDanger: {backgroundColor: colors.dangerSoft, borderColor: '#6B3434'},
  chipWarning: {backgroundColor: colors.warningSoft, borderColor: '#6B4A18'},
  chipPrimary: {backgroundColor: colors.primarySoft, borderColor: '#33496A'},
  chipText: {color: colors.text, fontSize: font.tiny},

  empty: {alignItems: 'center', paddingVertical: 40, gap: space.sm},
  emptyIcon: {color: colors.textFaint, fontSize: 28},
  emptyText: {color: colors.textDim, fontSize: font.small},

  loading: {alignItems: 'center', paddingVertical: space.xl, gap: space.sm},
  loadingText: {color: colors.textDim, fontSize: font.small},
  errorBox: {gap: space.sm},
  errorText: {color: colors.text, fontSize: font.small, lineHeight: 20},

  hint: {color: colors.textFaint, fontSize: font.tiny, lineHeight: 15},
  hintZh: {color: colors.textFaint},

  kvRow: {flexDirection: 'row', justifyContent: 'space-between', gap: space.md},
  kvKey: {color: colors.textDim, fontSize: font.small},
  kvValue: {color: colors.text, fontSize: font.small, flexShrink: 1, textAlign: 'right'},

  sheetRoot: {flex: 1, justifyContent: 'flex-end'},
  sheetBackdrop: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(0,0,0,0.6)',
  },
  formSheet: {
    backgroundColor: colors.bgElevated,
    borderTopLeftRadius: 16,
    borderTopRightRadius: 16,
    borderWidth: 1,
    borderColor: colors.border,
    maxHeight: '88%',
    paddingBottom: 20,
  },
  formSheetHead: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: space.lg,
    paddingTop: space.lg,
    paddingBottom: space.sm,
  },
  sheetClose: {color: colors.textDim, fontSize: 18},
  formSheetBody: {maxHeight: 520},
  formSheetContent: {paddingHorizontal: space.lg, paddingBottom: space.lg, gap: space.md},
});
