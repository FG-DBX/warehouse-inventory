import React, {useMemo, useState} from 'react';
import {StyleSheet, Text, View} from 'react-native';
import {
  apiErrorMessage,
  useGetMovementsQuery,
  useGetProductsQuery,
  useGetWarehousesQuery,
} from '../api/warehouseApi';
import {useNav} from '../nav/navigation';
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
  styles as ui,
} from '../components/ui';
import {colors, font, space} from '../theme';
import {formatDateTime, unitZh} from '../utils/format';
import type {MoveType} from '../types';

type Period = 'all' | 'today' | 'week';

export default function MovementsScreen({mode = 'movements'}: {mode?: 'movements' | 'journal'}) {
  const {back} = useNav();

  const [productId, setProductId] = useState<number | undefined>();
  const [warehouseId, setWarehouseId] = useState<number | undefined>();
  const [moveType, setMoveType] = useState<MoveType | undefined>();
  const [period, setPeriod] = useState<Period>('all');

  const filters = useMemo(
    () => ({productId, warehouseId, type: moveType}),
    [productId, warehouseId, moveType],
  );
  const movementsQuery = useGetMovementsQuery(filters);
  const productsQuery = useGetProductsQuery();
  const warehousesQuery = useGetWarehousesQuery();

  const rows = useMemo(() => {
    const items = movementsQuery.data ?? [];
    const now = Date.now();
    return items.filter(m => {
      if (period === 'today') {
        return now - new Date(m.createdAt).getTime() < 24 * 3600 * 1000;
      }
      if (period === 'week') {
        return now - new Date(m.createdAt).getTime() < 7 * 24 * 3600 * 1000;
      }
      return true;
    });
  }, [movementsQuery.data, period]);

  const title = mode === 'journal' ? 'Журнал операций' : 'Движение запасов';
  const titleZh = mode === 'journal' ? '操作日志' : '库存变动';

  return (
    <Screen>
      <Header title={title} titleZh={titleZh} onBack={back} />
      <Body>
        <View style={styles.filters}>
          <View style={styles.filterCol}>
            <Select
              labelRu="Товар"
              labelZh="商品"
              value={productId ? String(productId) : undefined}
              placeholder="Все товары"
              options={(productsQuery.data ?? []).map(p => ({value: String(p.id), label: p.name}))}
              onChange={value => setProductId(value === String(productId) ? undefined : Number(value))}
            />
          </View>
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
        </View>
        <View style={styles.filters}>
          <View style={styles.filterCol}>
            <Select
              labelRu="Тип"
              labelZh="类型"
              value={moveType}
              placeholder="Все типы"
              options={[
                {value: 'IN', label: 'Приход', zh: '入库'},
                {value: 'OUT', label: 'Расход', zh: '出库'},
              ]}
              onChange={value =>
                setMoveType(value === moveType ? undefined : (value as MoveType))
              }
            />
          </View>
          <View style={styles.filterCol}>
            <Select
              labelRu="Дата"
              labelZh="日期"
              value={period}
              placeholder="Всё время"
              options={[
                {value: 'today', label: 'Сегодня', zh: '今天'},
                {value: 'week', label: '7 дней', zh: '近7天'},
                {value: 'all', label: 'Всё время', zh: '全部'},
              ]}
              onChange={value => setPeriod(value as Period)}
            />
          </View>
        </View>

        {movementsQuery.isLoading ? <Loading /> : null}
        {movementsQuery.isError ? (
          <ErrorBox
            text={apiErrorMessage(movementsQuery.error)}
            onRetry={() => movementsQuery.refetch()}
          />
        ) : null}
        {!movementsQuery.isLoading && !movementsQuery.isError && rows.length === 0 ? (
          <EmptyState ru="Записей не найдено" zh="没有找到记录" />
        ) : null}

        {rows.map(m => {
          const isIn = m.type === 'IN';
          return (
            <Card key={m.id} style={[styles.row, isIn ? styles.rowIn : styles.rowOut]}>
              <View style={styles.rowHead}>
                <StatusChip
                  tone={isIn ? 'success' : 'danger'}
                  text={isIn ? 'IN / 入库' : 'OUT / 出库'}
                />
                <Text style={styles.time}>
                  {formatDateTime(new Date(m.createdAt).getTime())}
                </Text>
              </View>
              <Text style={styles.title}>
                {m.product.name}
                <Text style={styles.titleZh}> / {m.warehouse.name}</Text>
              </Text>
              <Text style={[styles.qty, isIn ? styles.qtyIn : styles.qtyOut]}>
                {isIn ? '+' : '−'}
                {m.qty} {m.product.unit}
                <Text style={styles.qtyZh}>
                  {' '}
                  / 共 {m.qty} {unitZh(m.product.unit)}
                </Text>
              </Text>
              {m.party ? <Text style={styles.party}>{m.party}</Text> : null}
              {m.note ? <Text style={styles.note}>{m.note}</Text> : null}
              <Text style={styles.operator}>
                Оператор: {m.operator?.name ?? '—'}
                <Text style={styles.operatorZh}> / 操作人</Text>
              </Text>
            </Card>
          );
        })}

        <Btn title="Обновить" titleZh="刷新" onPress={() => movementsQuery.refetch()} />
        <Text style={ui.hint}>
          Всего записей: {rows.length} <Text style={ui.hintZh}>/ 共 {rows.length} 条</Text>
        </Text>
      </Body>
    </Screen>
  );
}

const styles = StyleSheet.create({
  filters: {flexDirection: 'row', gap: space.sm},
  filterCol: {flex: 1},
  row: {gap: 4, borderLeftWidth: 3},
  rowIn: {borderLeftColor: colors.success},
  rowOut: {borderLeftColor: colors.danger},
  rowHead: {flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center'},
  time: {color: colors.textFaint, fontSize: font.tiny},
  title: {color: colors.text, fontSize: font.body, fontWeight: '600'},
  titleZh: {color: colors.textFaint, fontSize: font.tiny, fontWeight: '400'},
  qty: {fontSize: font.small, fontWeight: '600'},
  qtyIn: {color: colors.successText},
  qtyOut: {color: colors.dangerText},
  qtyZh: {color: colors.textFaint, fontSize: font.tiny, fontWeight: '400'},
  party: {color: colors.textDim, fontSize: font.tiny},
  note: {color: colors.textFaint, fontSize: font.tiny},
  operator: {color: colors.textFaint, fontSize: font.tiny, marginTop: 2},
  operatorZh: {color: colors.textFaint, fontSize: font.tiny},
});
