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
import {Body, Btn, Card, Field, Header, Screen, Select, StatusChip} from '../components/ui';
import {colors, font, space} from '../theme';
import {formatQty, unitZh} from '../utils/format';

export default function IssueScreen() {
  const {back} = useNav();
  const toast = useToast();

  const productsQuery = useGetProductsQuery();
  const warehousesQuery = useGetWarehousesQuery();
  const [createMovement, {isLoading}] = useCreateMovementMutation();

  // 按技术任务书流程：出库先选仓库，再选商品
  const [warehouseId, setWarehouseId] = useState<number | undefined>();
  const [productId, setProductId] = useState<number | undefined>();
  const [qty, setQty] = useState('');
  const [recipient, setRecipient] = useState('');
  const [note, setNote] = useState('');

  const products = productsQuery.data ?? [];
  const warehouses = warehousesQuery.data ?? [];
  const product = products.find(p => p.id === productId);
  const warehouse = warehouses.find(w => w.id === warehouseId);

  const stockQuery = useGetStockQuery(
    productId && warehouseId ? {productId, warehouseId} : undefined,
    {skip: !productId || !warehouseId},
  );
  const available = stockQuery.data?.[0]?.qty ?? 0;

  const submit = async () => {
    if (!productId || !warehouseId) {
      toast.show('Заполните обязательные поля: склад и товар / 请选择仓库和商品', 'error');
      return;
    }
    const value = Number(qty.replace(',', '.'));
    if (!Number.isFinite(value) || value <= 0 || !Number.isInteger(value)) {
      toast.show('Некорректное количество / 数量无效', 'error');
      return;
    }
    try {
      await createMovement({type: 'OUT', productId, warehouseId, qty: value, party: recipient, note}).unwrap();
      toast.show(`Расход проведён: −${value} / 出库成功`, 'success');
      back();
    } catch (error) {
      // 服务器返回 409：库存不足，并附带可用数量
      toast.show(apiErrorMessage(error), 'error');
    }
  };

  return (
    <Screen>
      <Header title="Регистрация расхода" titleZh="登记出库" onBack={back} />
      <Body>
        <Select
          labelRu="Склад"
          labelZh="仓库"
          required
          value={warehouseId ? String(warehouseId) : undefined}
          placeholder="Выберите склад / 选择仓库"
          options={warehouses.map(w => ({value: String(w.id), label: w.name, zh: w.address}))}
          onChange={value => {
            setWarehouseId(Number(value));
            setProductId(undefined);
          }}
          emptyText="Сначала добавьте склады / 请先添加仓库"
        />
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

        {product && warehouse ? (
          <View style={styles.availableRow}>
            <StatusChip
              tone={available > 0 ? 'success' : 'danger'}
              text={`Доступно: ${available} ${product.unit} / 可用：${available} ${unitZh(product.unit)}`}
            />
          </View>
        ) : null}

        <Field
          labelRu="Количество"
          labelZh="数量"
          required
          value={qty}
          onChangeText={setQty}
          placeholder={product ? `Не более ${available} ${product.unit}` : 'Введите количество'}
          keyboardType="number-pad"
          hint={
            product && warehouse
              ? `Остаток на складе «${warehouse.name}»: ${formatQty(available, product.unit)}`
              : undefined
          }
        />
        <Field
          labelRu="Получатель"
          labelZh="收货方"
          value={recipient}
          onChangeText={setRecipient}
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

        <Card tone="warning">
          <Text style={styles.rule}>
            При снижении остатка ниже минимального порога автоматически формируется
            оповещение.
            <Text style={styles.ruleZh}> 出库后若低于阈值，将自动生成预警。</Text>
          </Text>
        </Card>

        <View style={styles.actions}>
          <Btn title="Отправить" titleZh="提交" onPress={submit} disabled={isLoading} style={styles.action} />
          <Btn title="Отмена" titleZh="取消" tone="ghost" onPress={back} style={styles.action} />
        </View>
      </Body>
    </Screen>
  );
}

const styles = StyleSheet.create({
  availableRow: {flexDirection: 'row'},
  rule: {color: colors.textDim, fontSize: font.tiny, lineHeight: 16},
  ruleZh: {color: colors.textFaint},
  actions: {flexDirection: 'row', gap: space.md, marginTop: space.sm},
  action: {flex: 1},
});
