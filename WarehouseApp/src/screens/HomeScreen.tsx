import React from 'react';
import {StyleSheet, Text, View} from 'react-native';
import {useGetAlertsQuery, warehouseApi} from '../api/warehouseApi';
import {useNav} from '../nav/navigation';
import {useToast} from '../store/toast';
import {clearCredentials, selectUser} from '../store/authSlice';
import {useAppDispatch, useAppSelector} from '../store/store';
import {
  Body,
  Card,
  Header,
  Hint,
  MenuRow,
  Screen,
  StatusChip,
} from '../components/ui';
import {colors, font, space} from '../theme';
import {formatDate} from '../utils/format';

const roleTitle = (role: string) => (role === 'admin' ? 'Администратор' : 'Кладовщик');
const roleTitleZh = (role: string) => (role === 'admin' ? '管理员' : '仓库管理员');

export default function HomeScreen() {
  const user = useAppSelector(selectUser);
  const dispatch = useAppDispatch();
  const {go, reset} = useNav();
  const toast = useToast();
  const {data: alerts = []} = useGetAlertsQuery(undefined, {skip: !user});

  const logout = () => {
    dispatch(clearCredentials());
    dispatch(warehouseApi.util.resetApiState());
    reset('login');
    toast.show('Вы вышли из системы / 已退出系统');
  };

  if (!user) {
    return null;
  }

  const isAdmin = user.role === 'admin';

  return (
    <Screen>
      <Header title="Главный экран" titleZh="主界面" />
      <Body>
        <Card tone="primary" style={styles.greeting}>
          <View style={styles.greetingHead}>
            <Text style={styles.hello}>
              Здравствуйте, {user.name}!{' '}
              <Text style={styles.helloZh}>/ 您好！</Text>
            </Text>
            <StatusChip text={roleTitleZh(user.role)} tone="primary" />
          </View>
          <Text style={styles.role}>
            Роль: {roleTitle(user.role)}
            <Text style={styles.roleZh}> / 角色：{roleTitleZh(user.role)}</Text>
          </Text>
        </Card>

        {alerts.length > 0 ? (
          <Card tone="warning" style={styles.alertCard}>
            <Text style={styles.alertText}>
              ⚠ Оповещений о низком запасе: {alerts.length}
              <Text style={styles.alertZh}> / 低库存预警：{alerts.length}</Text>
            </Text>
          </Card>
        ) : (
          <Card tone="success" style={styles.alertCard}>
            <Text style={styles.alertText}>
              ✓ Все запасы выше минимального порога
              <Text style={styles.alertZh}> / 库存均高于阈值</Text>
            </Text>
          </Card>
        )}

        {isAdmin ? (
          <View style={styles.menu}>
            <MenuRow ru="Управление учётными записями" zh="账号管理" tone="success" icon="◍" onPress={() => go('users')} />
            <MenuRow ru="Управление товарами" zh="商品管理" tone="success" icon="▤" onPress={() => go('products')} />
            <MenuRow ru="Управление складами" zh="仓库管理" tone="success" icon="▥" onPress={() => go('warehouses')} />
            <MenuRow ru="Настройка порога" zh="设置阈值" tone="success" icon="◈" onPress={() => go('threshold')} />
            <MenuRow ru="Журнал операций" zh="操作日志" tone="success" icon="▦" onPress={() => go('movements', {mode: 'journal'})} />
          </View>
        ) : (
          <View style={styles.menu}>
            <MenuRow ru="Регистрация прихода" zh="登记入库" icon="↓" onPress={() => go('receipt')} />
            <MenuRow ru="Регистрация расхода" zh="登记出库" icon="↑" onPress={() => go('issue')} />
            <MenuRow ru="Просмотр остатков" zh="查看余量" icon="▤" onPress={() => go('stock')} />
            <MenuRow ru="Движение запасов" zh="库存变动" icon="⇄" onPress={() => go('movements')} />
            <MenuRow
              ru="Оповещения о низком запасе"
              zh="低库存预警"
              tone="warning"
              icon="⚠"
              badge={alerts.length}
              onPress={() => go('alerts')}
            />
          </View>
        )}

        <MenuRow ru="Выход" zh="退出" tone="danger" icon="⇥" onPress={logout} />

        <View style={styles.footer}>
          <Hint ru={`Дата: ${formatDate(Date.now())} · API: Django`} zh="版本 1.0" />
        </View>
      </Body>
    </Screen>
  );
}

const styles = StyleSheet.create({
  greeting: {gap: 6},
  greetingHead: {flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: space.sm},
  hello: {color: colors.text, fontSize: font.h2, fontWeight: '600', flexShrink: 1},
  helloZh: {color: colors.textFaint, fontSize: font.tiny, fontWeight: '400'},
  role: {color: colors.textDim, fontSize: font.small},
  roleZh: {color: colors.textFaint, fontSize: font.tiny},
  alertCard: {paddingVertical: 10},
  alertText: {color: colors.text, fontSize: font.small},
  alertZh: {color: colors.textFaint, fontSize: font.tiny},
  menu: {gap: space.sm},
  footer: {alignItems: 'center', marginTop: space.md},
});
