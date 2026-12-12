import React, {useState} from 'react';
import {StyleSheet, Text, View} from 'react-native';
import {
  apiErrorMessage,
  useCreateMovementMutation,
  useGetProductsQuery,
  useGetStockQuery,
  useGetWarehousesQuery,
} from '../api/warehouseApi';
import {useNav} from '../nav/navigation';
import {useToast} from '../store/toast';
import {
  Body,
  Btn,
  Card,
  Field,
  Header,
  Screen,
  Select,
} from '../components/ui';
import {colors, font, space} from '../theme';
import {formatQty, unitZh} from '../utils/format';

export default function ReceiptScreen() {
  const {back} = useNav();
  const toast = useToast();

  const productsQuery = useGetProductsQuery();
  const warehousesQuery = useGetWarehousesQuery();
  const [createMovement, {isLoading}] = useCreateMovementMutation();

  const [productId, setProductId] = useState<number | undefined>();
  const [warehouseId, setWarehouseId] = useState<number | undefined>();
  const [qty, setQty] = useState('');
  const [supplier, setSupplier] = useState('');
  const [note, setNote] = useState('');

  const products = productsQuery.data ?? [];
  const warehouses = warehousesQuery.data ?? [];
  const product = products.find(p => p.id === productId);
  const stockQuery = useGetStockQuery(
    productId && warehouseId ? {productId, warehouseId} : undefined,
    {skip: !productId || !warehouseId},
  );
  const current = stockQuery.data?.[0]?.qty ?? 0;

  const submit = async () => {
    if (!productId || !warehouseId) {
      toast.show('Заполните обязательные поля: товар и склад / 请选择商品和仓库', 'error');
      return;
    }
    const value = Number(qty.replace(',', '.'));
    if (!Number.isFinite(value) || value <= 0 || !Number.isInteger(value)) {
      toast.show('Некорректное количество / 数量无效', 'error');
      return;
    }
    try {
      await createMovement({
        type: 'IN',
        productId,
        warehouseId,
        qty: value,
        party: supplier,
        note,
      }).unwrap();
      toast.show(`Приход проведён: +${value} ${product?.unit ?? ''} / 入库成功`, 'success');
      back();
    } catch (error) {
      toast.show(apiErrorMessage(error), 'error');
    }
  };

  return (
    <Screen>
      <Header title="Регистрация прихода" titleZh="登记入库" onBack={back} />
      <Body>
        <Select
          labelRu="Товар"
          labelZh="商品"
          required
          value={productId ? String(productId) : undefined}
          placeholder="Выберите товар / 选择商品"
          options={products.map(p => ({value: String(p.id), label: `${p.name} · ${p.sku}`, zh: p.unit}))}
          onChange={value => setProductId(Number(value))}
          emptyText="Сначала добавьте товары / 请先添加商品"
        />
        <Select
          labelRu="Склад"
          labelZh="仓库"
          required
          value={warehouseId ? String(warehouseId) : undefined}
          placeholder="Выберите склад / 选择仓库"
          options={warehouses.map(w => ({value: String(w.id), label: w.name, zh: w.address}))}
          onChange={value => setWarehouseId(Number(value))}
          emptyText="Сначала добавьте склады / 请先添加仓库"
        />

        {product && warehouseId ? (
          <Card tone="primary">
            <Text style={styles.info}>
              Текущий остаток: {formatQty(current, product.unit)}
              <Text style={styles.infoZh}>
                {' '}
                / 当前余量：{current} {unitZh(product.unit)}
              </Text>
            </Text>
          </Card>
        ) : null}

        <Field
          labelRu="Количество"
          labelZh="数量"
          required
          value={qty}
          onChangeText={setQty}
          placeholder={product ? `Введите количество (${product.unit})` : 'Введите количество'}
          keyboardType="number-pad"
          hint={product ? `Единица измерения: ${product.unit}` : undefined}
        />
        <Field
          labelRu="Поставщик"
          labelZh="供应商"
          value={supplier}
          onChangeText={setSupplier}
          placeholder="Необязательно / 选填"
        />
        <Field
          labelRu="Примечание"
          labelZh="备注"
          value={note}
          onChangeText={setNote}
          placeholder="Необязательно / 选填"
          multiline
        />

        <View style={styles.actions}>
          <Btn title="Отправить" titleZh="提交" onPress={submit} disabled={isLoading} style={styles.action} />
          <Btn title="Отмена" titleZh="取消" tone="ghost" onPress={back} style={styles.action} />
        </View>
      </Body>
    </Screen>
  );
}

const styles = StyleSheet.create({
  info: {color: colors.text, fontSize: font.small},
  infoZh: {color: colors.textFaint, fontSize: font.tiny},
  actions: {flexDirection: 'row', gap: space.md, marginTop: space.sm},
  action: {flex: 1},
});
