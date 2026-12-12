import React, {useState} from 'react';
import {StyleSheet, Text, View} from 'react-native';
import {
  apiErrorMessage,
  useGetProductsQuery,
  useGetStockQuery,
  useSetThresholdMutation,
} from '../api/warehouseApi';
import {useNav} from '../nav/navigation';
import {useToast} from '../store/toast';
import {
  Body,
  Btn,
  Card,
  ErrorBox,
  Field,
  Header,
  KeyValue,
  Loading,
  Screen,
  Select,
  StatusChip,
  styles as ui,
} from '../components/ui';
import {colors, font, space} from '../theme';
import {formatQty, unitZh} from '../utils/format';

export default function ThresholdScreen({productId: initialProductId}: {productId?: string}) {
  const {back, go} = useNav();
  const toast = useToast();

  const productsQuery = useGetProductsQuery();
  const [productId, setProductId] = useState<number | undefined>(
    initialProductId ? Number(initialProductId) : undefined,
  );
  const products = productsQuery.data ?? [];
  const product = products.find(p => p.id === productId);

  const [setThreshold, {isLoading: saving}] = useSetThresholdMutation();
  const [value, setValue] = useState<string>(product ? String(product.threshold) : '');

  const stockQuery = useGetStockQuery(productId ? {productId} : undefined, {skip: !productId});
  const breakdown = stockQuery.data ?? [];
  const total = breakdown.reduce((sum, row) => sum + row.qty, 0);
  const alertsCount = breakdown.filter(row => row.qty < (product?.threshold ?? 0)).length;

  const save = async () => {
    if (!product) {
      toast.show('Выберите товар / 请选择商品', 'error');
      return;
    }
    const threshold = Number(value.replace(',', '.'));
    if (!Number.isFinite(threshold) || threshold < 0) {
      toast.show('Некорректное значение / 数值无效', 'error');
      return;
    }
    try {
      await setThreshold({id: product.id, threshold: Math.round(threshold)}).unwrap();
      toast.show('Порог сохранён / 阈值已保存', 'success');
    } catch (error) {
      toast.show(apiErrorMessage(error), 'error');
    }
  };

  return (
    <Screen>
      <Header title="Настройка порога" titleZh="设置阈值" onBack={back} />
      <Body>
        <Select
          labelRu="Товар"
          labelZh="商品"
          required
          value={productId ? String(productId) : undefined}
          placeholder="Выберите товар / 选择商品"
          options={products.map(p => ({value: String(p.id), label: `${p.name} · ${p.sku}`}))}
          onChange={id => {
            const next = Number(id);
            setProductId(next);
            const found = products.find(p => p.id === next);
            setValue(found ? String(found.threshold) : '');
          }}
          emptyText="Сначала добавьте товары / 请先添加商品"
        />

        {productsQuery.isLoading || stockQuery.isLoading ? <Loading /> : null}
        {productsQuery.isError ? (
          <ErrorBox text={apiErrorMessage(productsQuery.error)} onRetry={() => productsQuery.refetch()} />
        ) : null}

        {product ? (
          <>
            <Card style={styles.card}>
              <View style={styles.head}>
                <Text style={styles.title}>
                  {product.name}
                  <Text style={styles.titleZh}> / {product.sku}</Text>
                </Text>
                <StatusChip
                  text={alertsCount > 0 ? 'ниже порога' : 'в норме'}
                  tone={alertsCount > 0 ? 'warning' : 'success'}
                />
              </View>
              <KeyValue k="Категория / 分类" v={product.category} />
              <KeyValue k="Цена / 单价" v={`${product.price} руб.`} />
              <KeyValue
                k="Суммарный остаток / 合计余量"
                v={`${formatQty(total, product.unit)} (${total} ${unitZh(product.unit)})`}
              />
              <KeyValue
                k="Действующий порог / 当前阈值"
                v={`${product.threshold} ${product.unit}`}
              />
            </Card>

            <Card style={styles.card}>
              <Text style={styles.subtitle}>Остатки по складам / 各仓库余量</Text>
              {breakdown.length === 0 ? (
                <Text style={ui.hint}>Остатков нет / 暂无库存</Text>
              ) : (
                breakdown.map(row => (
                  <KeyValue
                    key={row.id}
                    k={row.warehouse.name}
                    v={`${formatQty(row.qty, product.unit)} (${row.qty} ${unitZh(product.unit)})`}
                  />
                ))
              )}
            </Card>

            <Field
              labelRu="Минимальный порог"
              labelZh="最低阈值"
              required
              value={value}
              onChangeText={setValue}
              keyboardType="number-pad"
              placeholder="10"
              hint="Оповещение формируется, когда остаток становится меньше порога"
            />

            <Btn
              title="Сохранить"
              titleZh="保存"
              tone="success"
              onPress={save}
              disabled={saving}
            />
            {alertsCount > 0 ? (
              <Btn
                title={`Открыть оповещения (${alertsCount})`}
                titleZh="查看预警"
                tone="ghost"
                onPress={() => go('alerts')}
              />
            ) : null}
          </>
        ) : (
          <Text style={styles.empty}>
            Выберите товар, чтобы настроить минимальный порог запаса.
            <Text style={styles.emptyZh}> 选择商品后可设置最低库存阈值。</Text>
          </Text>
        )}

        <Text style={ui.hint}>
          Изменение порога сразу пересчитывает оповещения о низком запасе.
          <Text style={ui.hintZh}> 修改阈值会立即重算低库存预警。</Text>
        </Text>
      </Body>
    </Screen>
  );
}

const styles = StyleSheet.create({
  card: {gap: 6},
  head: {flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: space.sm},
  title: {color: colors.text, fontSize: font.body, fontWeight: '600', flexShrink: 1},
  titleZh: {color: colors.textFaint, fontSize: font.tiny, fontWeight: '400'},
  subtitle: {color: colors.textDim, fontSize: font.small, marginBottom: 2},
  empty: {color: colors.textDim, fontSize: font.small, lineHeight: 20},
  emptyZh: {color: colors.textFaint, fontSize: font.tiny},
});
