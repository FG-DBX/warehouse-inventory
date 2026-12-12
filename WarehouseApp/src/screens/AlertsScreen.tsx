import React from 'react';
import {StyleSheet, Text, View} from 'react-native';
import {apiErrorMessage, useGetAlertsQuery} from '../api/warehouseApi';
import {useNav} from '../nav/navigation';
import {useToast} from '../store/toast';
import {
  Body,
  Btn,
  Card,
  EmptyState,
  ErrorBox,
  Header,
  LinkBtn,
  Loading,
  Screen,
  StatusChip,
} from '../components/ui';
import {colors, font, space} from '../theme';
import {formatDateTime, unitZh} from '../utils/format';

export default function AlertsScreen() {
  const {back, go} = useNav();
  const toast = useToast();
  const alertsQuery = useGetAlertsQuery();
  const alerts = alertsQuery.data ?? [];

  return (
    <Screen>
      <Header title="Оповещения о низком запасе" titleZh="低库存预警" onBack={back} />
      <Body>
        {alertsQuery.isLoading ? <Loading /> : null}
        {alertsQuery.isError ? (
          <ErrorBox text={apiErrorMessage(alertsQuery.error)} onRetry={() => alertsQuery.refetch()} />
        ) : null}

        {!alertsQuery.isLoading && !alertsQuery.isError && alerts.length === 0 ? (
          <EmptyState ru="Нет оповещений — все запасы выше порога" zh="暂无预警" />
        ) : null}

        {alerts.map(alert => {
          const empty = alert.qty === 0;
          return (
            <Card key={alert.id} tone={empty ? 'danger' : 'warning'} style={styles.card}>
              <View style={styles.head}>
                <Text style={styles.title} numberOfLines={1}>
                  ⚠ {alert.product.name}
                  <Text style={styles.titleZh}> / {alert.warehouse.name}</Text>
                </Text>
                <StatusChip
                  tone={empty ? 'danger' : 'warning'}
                  text={empty ? 'нет запаса' : 'ниже порога'}
                />
              </View>
              <Text style={styles.line}>
                Остаток: {alert.qty} {alert.product.unit} · Порог: {alert.threshold}{' '}
                {alert.product.unit}
                <Text style={styles.lineZh}>
                  {' '}
                  / 余量：{alert.qty} {unitZh(alert.product.unit)} · 阈值：{alert.threshold}
                </Text>
              </Text>
              <Text style={styles.meta}>
                Зафиксировано: {formatDateTime(new Date(alert.at).getTime())}
                <Text style={styles.metaZh}> / 记录时间</Text>
              </Text>
              <View style={styles.actionRow}>
                <LinkBtn title="Оформить приход / 补货入库 →" onPress={() => go('receipt')} />
              </View>
            </Card>
          );
        })}

        <Btn
          title="Обновить"
          titleZh="刷新"
          onPress={() => {
            alertsQuery.refetch();
            toast.show('Оповещения обновлены / 已刷新');
          }}
        />
        <Text style={styles.foot}>
          Оповещение формируется автоматически, когда остаток на складе становится ниже
          минимального порога товара.
          <Text style={styles.footZh}> 库存低于阈值时自动生成预警。</Text>
        </Text>
      </Body>
    </Screen>
  );
}

const styles = StyleSheet.create({
  card: {gap: 4},
  head: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: space.sm},
  title: {color: colors.text, fontSize: font.body, fontWeight: '600', flexShrink: 1},
  titleZh: {color: colors.textFaint, fontSize: font.tiny, fontWeight: '400'},
  line: {color: colors.text, fontSize: font.small},
  lineZh: {color: colors.textFaint, fontSize: font.tiny},
  meta: {color: colors.textFaint, fontSize: font.tiny},
  metaZh: {color: colors.textFaint, fontSize: font.tiny},
  actionRow: {marginTop: 4, flexDirection: 'row'},
  foot: {color: colors.textFaint, fontSize: font.tiny, lineHeight: 15},
  footZh: {color: colors.textFaint},
});
