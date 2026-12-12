import React, {useState} from 'react';
import {Alert, Pressable, StyleSheet, Text, View} from 'react-native';
import {
  apiErrorMessage,
  useDeleteWarehouseMutation,
  useGetStockQuery,
  useGetWarehousesQuery,
  useSaveWarehouseMutation,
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
import {colors, font, space} from '../theme';
import type {Warehouse} from '../types';

interface FormState {
  name: string;
  address: string;
  manager: string;
  phone: string;
}

const emptyForm: FormState = {name: '', address: '', manager: '', phone: ''};

export default function WarehousesScreen() {
  const {back} = useNav();
  const toast = useToast();
  const warehousesQuery = useGetWarehousesQuery();
  const stockQuery = useGetStockQuery();
  const [saveWarehouse, {isLoading: saving}] = useSaveWarehouseMutation();
  const [deleteWarehouse] = useDeleteWarehouseMutation();

  const [open, setOpen] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<FormState>(emptyForm);

  const openForm = (warehouse?: Warehouse) => {
    if (warehouse) {
      setEditingId(warehouse.id);
      setForm({
        name: warehouse.name,
        address: warehouse.address,
        manager: warehouse.manager,
        phone: warehouse.phone,
      });
    } else {
      setEditingId(null);
      setForm(emptyForm);
    }
    setOpen(true);
  };

  const save = async () => {
    if (!form.name.trim()) {
      toast.show('Заполните обязательное поле: название / 请填写仓库名称', 'error');
      return;
    }
    try {
      await saveWarehouse({
        id: editingId ?? undefined,
        name: form.name.trim(),
        address: form.address.trim() || '—',
        manager: form.manager.trim() || '—',
        phone: form.phone.trim() || '—',
      }).unwrap();
      setOpen(false);
      toast.show(editingId ? 'Склад обновлён / 仓库已更新' : 'Склад добавлен / 仓库已添加', 'success');
    } catch (error) {
      toast.show(apiErrorMessage(error), 'error');
    }
  };

  const remove = (warehouse: Warehouse) => {
    Alert.alert('Удалить склад?', warehouse.name, [
      {text: 'Отмена', style: 'cancel'},
      {
        text: 'Удалить',
        style: 'destructive',
        onPress: async () => {
          try {
            await deleteWarehouse(warehouse.id).unwrap();
            toast.show('Склад удалён / 仓库已删除');
          } catch (error) {
            toast.show(apiErrorMessage(error), 'error');
          }
        },
      },
    ]);
  };

  const stock = stockQuery.data ?? [];

  return (
    <Screen>
      <Header
        title="Управление складами"
        titleZh="仓库管理"
        onBack={back}
        right={
          <Pressable onPress={() => openForm()} hitSlop={10}>
            <Text style={styles.plus}>＋</Text>
          </Pressable>
        }
      />
      <Body>
        <Btn title="Добавить склад" titleZh="添加仓库" tone="success" onPress={() => openForm()} />

        {warehousesQuery.isLoading ? <Loading /> : null}
        {warehousesQuery.isError ? (
          <ErrorBox text={apiErrorMessage(warehousesQuery.error)} onRetry={() => warehousesQuery.refetch()} />
        ) : null}
        {!warehousesQuery.isLoading && !warehousesQuery.isError && (warehousesQuery.data ?? []).length === 0 ? (
          <EmptyState ru="Складов пока нет" zh="暂无仓库" />
        ) : null}

        {(warehousesQuery.data ?? []).map(warehouse => {
          const own = stock.filter(s => s.warehouse.id === warehouse.id);
          const positions = own.filter(s => s.qty > 0).length;
          const units = own.reduce((sum, s) => sum + s.qty, 0);
          return (
            <Card key={warehouse.id} style={styles.card}>
              <View style={styles.head}>
                <Text style={styles.title}>{warehouse.name}</Text>
                <StatusChip text={`${positions} поз.`} tone="primary" />
              </View>
              <Text style={styles.line}>
                Адрес: {warehouse.address}
                <Text style={styles.dim}> / 地址</Text>
              </Text>
              <Text style={styles.line}>
                Заведующий: {warehouse.manager}
                <Text style={styles.dim}> / 负责人</Text>
              </Text>
              <Text style={styles.line}>
                Тел.: {warehouse.phone}
                <Text style={styles.dim}> / 电话</Text>
              </Text>
              <Text style={styles.dim}>
                Всего единиц: {units} / 合计数量：{units}
              </Text>
              <View style={styles.actions}>
                <LinkBtn title="Редактировать" tone="primary" onPress={() => openForm(warehouse)} />
                <LinkBtn title="Удалить" tone="danger" onPress={() => remove(warehouse)} />
              </View>
            </Card>
          );
        })}
      </Body>

      <Sheet
        visible={open}
        title={editingId ? 'Редактирование склада' : 'Новый склад'}
        titleZh={editingId ? '编辑仓库' : '新增仓库'}
        onClose={() => setOpen(false)}>
        <Field labelRu="Название" labelZh="名称" required value={form.name} onChangeText={v => setForm({...form, name: v})} placeholder="Склад №1" />
        <Field labelRu="Адрес" labelZh="地址" value={form.address} onChangeText={v => setForm({...form, address: v})} placeholder="ул. Гоголя, 10" />
        <Field labelRu="Заведующий" labelZh="负责人" value={form.manager} onChangeText={v => setForm({...form, manager: v})} placeholder="Иванов И.И." />
        <Field labelRu="Телефон" labelZh="电话" value={form.phone} onChangeText={v => setForm({...form, phone: v})} placeholder="+7 999 123-45-67" keyboardType="phone-pad" />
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
  card: {gap: 3},
  head: {flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: space.sm},
  title: {color: colors.text, fontSize: font.body, fontWeight: '600', flexShrink: 1},
  line: {color: colors.textDim, fontSize: font.small},
  dim: {color: colors.textFaint, fontSize: font.tiny},
  actions: {flexDirection: 'row', gap: space.lg, marginTop: 6},
});
