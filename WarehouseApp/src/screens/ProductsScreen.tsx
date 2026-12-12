import React, {useMemo, useState} from 'react';
import {Alert, Pressable, StyleSheet, Text, TextInput, View} from 'react-native';
import {
  apiErrorMessage,
  useDeleteProductMutation,
  useGetProductsQuery,
  useSaveProductMutation,
} from '../api/warehouseApi';
import {useNav} from '../nav/navigation';
import {useToast} from '../store/toast';
import {
  Body,
  Btn,
  Card,
  EmptyState,
  ErrorBox,
  Field,
  Header,
  LinkBtn,
  Loading,
  Screen,
  Sheet,
  StatusChip,
} from '../components/ui';
import {colors, font, radius, space} from '../theme';
import {formatMoney, unitZh} from '../utils/format';
import type {Product} from '../types';

interface FormState {
  name: string;
  sku: string;
  price: string;
  category: string;
  unit: string;
  threshold: string;
}

const emptyForm: FormState = {name: '', sku: '', price: '', category: '', unit: 'шт', threshold: '0'};

export default function ProductsScreen() {
  const {back, go} = useNav();
  const toast = useToast();
  const productsQuery = useGetProductsQuery();
  const [saveProduct, {isLoading: saving}] = useSaveProductMutation();
  const [deleteProduct] = useDeleteProductMutation();

  const [query, setQuery] = useState('');
  const [open, setOpen] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<FormState>(emptyForm);

  const rows = useMemo(() => {
    const q = query.trim().toLowerCase();
    return (productsQuery.data ?? []).filter(
      p =>
        !q ||
        p.name.toLowerCase().includes(q) ||
        p.sku.toLowerCase().includes(q) ||
        p.category.toLowerCase().includes(q),
    );
  }, [productsQuery.data, query]);

  const openForm = (product?: Product) => {
    if (product) {
      setEditingId(product.id);
      setForm({
        name: product.name,
        sku: product.sku,
        price: String(product.price),
        category: product.category,
        unit: product.unit,
        threshold: String(product.threshold),
      });
    } else {
      setEditingId(null);
      setForm(emptyForm);
    }
    setOpen(true);
  };

  const save = async () => {
    if (!form.name.trim() || !form.sku.trim()) {
      toast.show('Заполните обязательные поля: название и SKU / 请填写名称和SKU', 'error');
      return;
    }
    const price = Number(form.price.replace(',', '.'));
    const threshold = Number(form.threshold.replace(',', '.'));
    if (!Number.isFinite(price) || price < 0) {
      toast.show('Некорректная цена / 价格无效', 'error');
      return;
    }
    if (!Number.isFinite(threshold) || threshold < 0) {
      toast.show('Некорректный минимальный порог / 阈值无效', 'error');
      return;
    }
    try {
      await saveProduct({
        id: editingId ?? undefined,
        name: form.name.trim(),
        sku: form.sku.trim(),
        price,
        category: form.category.trim() || 'Без категории',
        unit: form.unit.trim() || 'шт',
        threshold: Math.round(threshold),
      }).unwrap();
      setOpen(false);
      toast.show(editingId ? 'Товар обновлён / 商品已更新' : 'Товар добавлен / 商品已添加', 'success');
    } catch (error) {
      toast.show(apiErrorMessage(error), 'error');
    }
  };

  const remove = (product: Product) => {
    Alert.alert('Удалить товар?', `${product.name} (${product.sku})`, [
      {text: 'Отмена', style: 'cancel'},
      {
        text: 'Удалить',
        style: 'destructive',
        onPress: async () => {
          try {
            await deleteProduct(product.id).unwrap();
            toast.show('Товар удалён / 商品已删除');
          } catch (error) {
            toast.show(apiErrorMessage(error), 'error');
          }
        },
      },
    ]);
  };

  return (
    <Screen>
      <Header
        title="Управление товарами"
        titleZh="商品管理"
        onBack={back}
        right={
          <Pressable onPress={() => openForm()} hitSlop={10}>
            <Text style={styles.plus}>＋</Text>
          </Pressable>
        }
      />
      <Body>
        <View style={styles.searchWrap}>
          <Text style={styles.searchIcon}>⌕</Text>
          <TextInput
            value={query}
            onChangeText={setQuery}
            placeholder="Поиск / 搜索…"
            placeholderTextColor={colors.textFaint}
            style={styles.search}
          />
        </View>

        <Btn title="Добавить товар" titleZh="添加商品" tone="success" onPress={() => openForm()} />

        {productsQuery.isLoading ? <Loading /> : null}
        {productsQuery.isError ? (
          <ErrorBox text={apiErrorMessage(productsQuery.error)} onRetry={() => productsQuery.refetch()} />
        ) : null}
        {!productsQuery.isLoading && !productsQuery.isError && rows.length === 0 ? (
          <EmptyState ru="По поиску ничего не найдено" zh="没有找到结果" />
        ) : null}

        {rows.map(product => (
          <Card key={product.id} style={styles.card}>
            <View style={styles.head}>
              <Text style={styles.title}>{product.name}</Text>
              <StatusChip text={`порог ${product.threshold}`} tone="primary" />
            </View>
            <Text style={styles.line}>
              {product.sku} · {formatMoney(product.price)} · {product.unit}
              <Text style={styles.lineZh}> / 单位：{unitZh(product.unit)}</Text>
            </Text>
            <Text style={styles.dim}>Категория: {product.category}</Text>
            <View style={styles.actions}>
              <LinkBtn title="Редактировать" tone="primary" onPress={() => openForm(product)} />
              <LinkBtn title="Порог" onPress={() => go('threshold', {productId: String(product.id)})} />
              <LinkBtn title="Удалить" tone="danger" onPress={() => remove(product)} />
            </View>
          </Card>
        ))}
      </Body>

      <Sheet
        visible={open}
        title={editingId ? 'Редактирование товара' : 'Новый товар'}
        titleZh={editingId ? '编辑商品' : '新增商品'}
        onClose={() => setOpen(false)}>
        <Field labelRu="Наименование" labelZh="名称" required value={form.name} onChangeText={v => setForm({...form, name: v})} placeholder="Например, Товар A" />
        <Field labelRu="Артикул (SKU)" labelZh="编号" required value={form.sku} onChangeText={v => setForm({...form, sku: v})} placeholder="SKU-001" autoCapitalize="characters" />
        <Field labelRu="Цена, руб." labelZh="单价" value={form.price} onChangeText={v => setForm({...form, price: v})} placeholder="100" keyboardType="number-pad" />
        <Field labelRu="Категория" labelZh="分类" value={form.category} onChangeText={v => setForm({...form, category: v})} placeholder="Продукты" />
        <Field labelRu="Единица измерения" labelZh="单位" value={form.unit} onChangeText={v => setForm({...form, unit: v})} placeholder="шт" hint="шт, кг, л, уп" />
        <Field labelRu="Минимальный порог" labelZh="最小阈值" value={form.threshold} onChangeText={v => setForm({...form, threshold: v})} placeholder="10" keyboardType="number-pad" hint="При остатке ниже порога формируется оповещение" />
        <Btn
          title={editingId ? 'Сохранить' : 'Добавить'}
          titleZh={editingId ? '保存' : '添加'}
          tone="success"
          onPress={save}
          disabled={saving}
        />
      </Sheet>
    </Screen>
  );
}

const styles = StyleSheet.create({
  plus: {color: colors.text, fontSize: 24, paddingRight: space.sm, marginTop: -2},
  searchWrap: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: colors.cardAlt,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: radius.control,
    paddingHorizontal: space.md,
  },
  searchIcon: {color: colors.textFaint, fontSize: 16, marginRight: 8},
  search: {flex: 1, color: colors.text, fontSize: font.body, paddingVertical: 10},
  card: {gap: 4},
  head: {flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: space.sm},
  title: {color: colors.text, fontSize: font.body, fontWeight: '600', flexShrink: 1},
  line: {color: colors.textDim, fontSize: font.small},
  lineZh: {color: colors.textFaint, fontSize: font.tiny},
  dim: {color: colors.textFaint, fontSize: font.tiny},
  actions: {flexDirection: 'row', gap: space.lg, marginTop: 6},
});
