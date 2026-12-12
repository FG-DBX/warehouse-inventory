import React, {useMemo, useState} from 'react';
import {Pressable, StyleSheet, Text, TextInput, View} from 'react-native';
import {apiErrorMessage, useGetStockQuery, useGetWarehousesQuery} from '../api/warehouseApi';
import {useNav} from '../nav/navigation';
import {useToast} from '../store/toast';
import {
  Body,
  Btn,
  Card,
  EmptyState,
  ErrorBox,
  Header,
  Loading,
  Screen,
  Select,
  StatusChip,
} from '../components/ui';
import {colors, font, radius, space} from '../theme';
import {formatDateTime, formatQty, unitZh} from '../utils/format';

export default function StockScreen() {
  const {back} = useNav();
  const toast = useToast();
  const stockQuery = useGetStockQuery();
  const warehousesQuery = useGetWarehousesQuery();

  const [query, setQuery] = useState('');
  const [warehouseId, setWarehouseId] = useState<number | undefined>();
  const [productId, setProductId] = useState<number | undefined>();

  const rows = useMemo(() => {
    const items = stockQuery.data ?? [];
    const q = query.trim().toLowerCase();
    return items
      .filter(row => (warehouseId ? row.warehouse.id === warehouseId : true))
      .filter(row => (productId ? row.product.id === productId : true))
      .filter(
        row =>
          !q ||
          row.product.name.toLowerCase().includes(q) ||
          row.product.sku.toLowerCase().includes(q),
      )
      .sort((a, b) => (a.product.name > b.product.name ? 1 : -1));
  }, [stockQuery.data, query, warehouseId, productId]);

  const products = useMemo(() => {
    const map = new Map<number, string>();
    (stockQuery.data ?? []).forEach(row => map.set(row.product.id, row.product.name));
    return Array.from(map.entries());
  }, [stockQuery.data]);

  const refresh = async () => {
    await stockQuery.refetch();
    toast.show('Данные обновлены / 已刷新');
  };

  return (
    <Screen>
      <Header
        title="Остатки"
        titleZh="库存余量"
        onBack={back}
        right={
          <Pressable onPress={refresh} hitSlop={10}>
            <Text style={styles.refreshIcon}>⟳</Text>
          </Pressable>
        }
      />
      <Body>
        <View style={styles.searchWrap}>
          <Text style={styles.searchIcon}>⌕</Text>
          <TextInput
            value={query}
            onChangeText={setQuery}
            placeholder="Поиск по товару или SKU / 搜索商品"
            placeholderTextColor={colors.textFaint}
            style={styles.search}
          />
        </View>

        <View style={styles.filters}>
          <View style={styles.filterCol}>
            <Select
              labelRu="Склад"
              labelZh="仓库"
              value={warehouseId ? String(warehouseId) : undefined}
              placeholder="Все склады"
              options={(warehousesQuery.data ?? []).map(w => ({value: String(w.id), label: w.name}))}
              onChange={value => setWarehouseId(value === String(warehouseId) ? undefined : Number(value))}
            />
          </View>
          <View style={styles.filterCol}>
            <Select
              labelRu="Товар"
              labelZh="商品"
              value={productId ? String(productId) : undefined}
              placeholder="Все товары"
              options={products.map(([id, name]) => ({value: String(id), label: name}))}
              onChange={value => setProductId(value === String(productId) ? undefined : Number(value))}
            />
          </View>
        </View>

        {stockQuery.isLoading ? <Loading /> : null}
        {stockQuery.isError ? (
          <ErrorBox text={apiErrorMessage(stockQuery.error)} onRetry={() => stockQuery.refetch()} />
        ) : null}

        {!stockQuery.isLoading && !stockQuery.isError && rows.length === 0 ? (
          <EmptyState ru="Данных не найдено" zh="没有找到数据" />
        ) : null}

        {rows.map(row => {
          const low = row.qty < row.product.threshold;
          return (
            <Card key={row.id} style={styles.row}>
              <View style={styles.rowHead}>
                <Text style={styles.rowTitle} numberOfLines={1}>
                  {row.product.name}
                  <Text style={styles.rowTitleZh}> / {row.product.category}</Text>
                </Text>
                {low ? <StatusChip text="ниже порога" tone="warning" /> : null}
              </View>
              <Text style={styles.rowSub}>{row.warehouse.name}</Text>
              <Text style={styles.qty}>
                Остаток: {formatQty(row.qty, row.product.unit)}
                <Text style={styles.qtyZh}>
                  {' '}
                  / 余量：{row.qty} {unitZh(row.product.unit)}
                </Text>
              </Text>
              <Text style={styles.updated}>
                Обновлено: {formatDateTime(new Date(row.updatedAt).getTime())}
                <Text style={styles.updatedZh}> / 更新时间</Text>
              </Text>
            </Card>
          );
        })}

        <Btn title="Обновить" titleZh="刷新" onPress={refresh} />
      </Body>
    </Screen>
  );
}

const styles = StyleSheet.create({
  refreshIcon: {color: colors.textDim, fontSize: 20, paddingRight: space.sm},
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
  filters: {flexDirection: 'row', gap: space.sm},
  filterCol: {flex: 1},
  row: {gap: 4},
  rowHead: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 8},
  rowTitle: {color: colors.text, fontSize: font.body, fontWeight: '600', flexShrink: 1},
  rowTitleZh: {color: colors.textFaint, fontSize: font.tiny, fontWeight: '400'},
  rowSub: {color: colors.textDim, fontSize: font.small},
  qty: {color: colors.text, fontSize: font.small},
  qtyZh: {color: colors.textFaint, fontSize: font.tiny},
  updated: {color: colors.textFaint, fontSize: font.tiny, marginTop: 2},
  updatedZh: {color: colors.textFaint, fontSize: font.tiny},
});
