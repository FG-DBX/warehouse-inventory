import React, {useState} from 'react';
import {Pressable, StyleSheet, Text, View} from 'react-native';
import {
  apiErrorMessage,
  useGetUsersQuery,
  useSaveUserMutation,
  useToggleUserMutation,
} from '../api/warehouseApi';
import {useNav} from '../nav/navigation';
import {useToast} from '../store/toast';
import {selectUser} from '../store/authSlice';
import {useAppSelector} from '../store/store';
import {
  Body,
  Btn,
  Card,
  ErrorBox,
  Field,
  Header,
  LinkBtn,
  Loading,
  Screen,
  Select,
  Sheet,
  StatusChip,
} from '../components/ui';
import {colors, font, space} from '../theme';
import type {Role, User} from '../types';

interface FormState {
  name: string;
  login: string;
  password: string;
  role: Role;
}

const emptyForm: FormState = {name: '', login: '', password: '', role: 'clerk'};

export default function UsersScreen() {
  const {back} = useNav();
  const toast = useToast();
  const me = useAppSelector(selectUser);
  const usersQuery = useGetUsersQuery();
  const [saveUser, {isLoading: saving}] = useSaveUserMutation();
  const [toggleUser] = useToggleUserMutation();

  const [open, setOpen] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<FormState>(emptyForm);

  const openForm = (user?: User) => {
    if (user) {
      setEditingId(user.id);
      setForm({name: user.name, login: user.login, password: '', role: user.role});
    } else {
      setEditingId(null);
      setForm(emptyForm);
    }
    setOpen(true);
  };

  const save = async () => {
    if (!form.name.trim() || !form.login.trim()) {
      toast.show('Заполните обязательные поля / 请填写必填项', 'error');
      return;
    }
    if (!editingId && !form.password.trim()) {
      toast.show('Введите пароль / 请输入密码', 'error');
      return;
    }
    try {
      await saveUser({
        id: editingId ?? undefined,
        name: form.name.trim(),
        login: form.login.trim().toLowerCase(),
        password: form.password.trim() || undefined,
        role: form.role,
      }).unwrap();
      setOpen(false);
      toast.show(
        editingId ? 'Учётная запись обновлена / 账号已更新' : 'Учётная запись создана / 账号已创建',
        'success',
      );
    } catch (error) {
      toast.show(apiErrorMessage(error), 'error');
    }
  };

  const toggle = async (user: User) => {
    try {
      await toggleUser(user.id).unwrap();
      toast.show(user.active ? 'Учётная запись заблокирована / 账号已锁定' : 'Учётная запись активирована / 账号已启用');
    } catch (error) {
      toast.show(apiErrorMessage(error), 'error');
    }
  };

  return (
    <Screen>
      <Header
        title="Управление учётными записями"
        titleZh="账号管理"
        onBack={back}
        right={
          <Pressable onPress={() => openForm()} hitSlop={10}>
            <Text style={styles.plus}>＋</Text>
          </Pressable>
        }
      />
      <Body>
        <Btn title="Создать учётную запись" titleZh="创建账号" tone="success" onPress={() => openForm()} />

        {usersQuery.isLoading ? <Loading /> : null}
        {usersQuery.isError ? (
          <ErrorBox text={apiErrorMessage(usersQuery.error)} onRetry={() => usersQuery.refetch()} />
        ) : null}

        {(usersQuery.data ?? []).map(user => (
          <Card key={user.id} style={[styles.card, !user.active && styles.cardBlocked]}>
            <View style={styles.head}>
              <Text style={styles.title}>
                {user.name}
                {user.id === me?.id ? <Text style={styles.me}> (вы)</Text> : null}
              </Text>
              <StatusChip
                text={user.active ? 'Активен' : 'Заблокирован'}
                tone={user.active ? 'success' : 'danger'}
              />
            </View>
            <Text style={styles.line}>
              Логин: {user.login}
              <Text style={styles.dim}> / 登录名</Text>
            </Text>
            <Text style={styles.line}>
              Роль: {user.role === 'admin' ? 'Администратор' : 'Кладовщик'}
              <Text style={styles.dim}> / 角色：{user.role === 'admin' ? '管理员' : '仓库管理员'}</Text>
            </Text>
            <View style={styles.actions}>
              <LinkBtn title="Редактировать" tone="primary" onPress={() => openForm(user)} />
              <LinkBtn
                title={user.active ? 'Заблокировать' : 'Активировать'}
                tone={user.active ? 'danger' : 'default'}
                onPress={() => toggle(user)}
              />
            </View>
          </Card>
        ))}
      </Body>

      <Sheet
        visible={open}
        title={editingId ? 'Редактирование учётной записи' : 'Новая учётная запись'}
        titleZh={editingId ? '编辑账号' : '新增账号'}
        onClose={() => setOpen(false)}>
        <Field labelRu="ФИО" labelZh="姓名" required value={form.name} onChangeText={v => setForm({...form, name: v})} placeholder="Иван Петров" />
        <Field labelRu="Логин" labelZh="登录名" required value={form.login} onChangeText={v => setForm({...form, login: v})} placeholder="ckadmin" autoCapitalize="none" />
        <Field
          labelRu={editingId ? 'Новый пароль' : 'Пароль'}
          labelZh="密码"
          required={!editingId}
          value={form.password}
          onChangeText={v => setForm({...form, password: v})}
          placeholder={editingId ? 'Оставьте пустым, чтобы не менять' : '123456'}
          autoCapitalize="none"
        />
        <Select
          labelRu="Роль"
          labelZh="角色"
          required
          value={form.role}
          placeholder="Выберите роль / 选择角色"
          options={[
            {value: 'clerk', label: 'Кладовщик', zh: '仓库管理员'},
            {value: 'admin', label: 'Администратор', zh: '管理员'},
          ]}
          onChange={value => setForm({...form, role: value as Role})}
        />
        <Btn
          title={editingId ? 'Сохранить' : 'Создать'}
          titleZh={editingId ? '保存' : '创建'}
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
  cardBlocked: {borderColor: '#6B3434'},
  head: {flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: space.sm},
  title: {color: colors.text, fontSize: font.body, fontWeight: '600', flexShrink: 1},
  me: {color: colors.textFaint, fontSize: font.tiny, fontWeight: '400'},
  line: {color: colors.textDim, fontSize: font.small},
  dim: {color: colors.textFaint, fontSize: font.tiny},
  actions: {flexDirection: 'row', gap: space.lg, marginTop: 6},
});
