import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Route, Routes, Link, useLocation } from "react-router-dom";
import { Menu, Button, Divider, Modal } from 'antd';
import DB_table from "./components/DB_table.jsx";
import Login from "./components/login.jsx";
import Register from "./components/register.jsx";
import Profile from "./components/profile.jsx";
import EditRecord from "./components/editRecord.jsx";
import AddRecord  from "./components/addRecord.jsx";
import '@ant-design/v5-patch-for-react-19';
import './index.css';
import { MenuOutlined } from '@ant-design/icons';

const DB_tables = [
  { name: "Базовые стипендии", path: "/basic_scholarship/" },
  { name: "Коэффициенты по ВУЗам", path: "/university_coefficient/" },
  { name: "Университетские группы", path: "/university_group/" },
  { name: "Студенты", path: "/student/" },
  { name: "История назначения стипендий", path: "/scholarship_history/" },
];

const App = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const location = useLocation();

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    setIsAuthenticated(!!token);
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('id_user');
    setIsAuthenticated(false);
  };
  const showModal = () => {
    setIsModalVisible(true);
  };

  const handleCancel = () => {
    setIsModalVisible(false);
  };

  const isAuthPage = location.pathname === "/login/" || location.pathname === "/register/";
  const isProfilePage = location.pathname === "/profile/";
  const isTablePage = DB_tables.some(table => table.path === location.pathname);
  const isEditPage = location.pathname.startsWith("/update/");
  const isAddPage = location.pathname.startsWith("/create/");
  const isMainPage = location.pathname === "/";

  return (
    <>
      {!isMainPage && (
        <div style={{ position: 'absolute', top: '16px', left: '36px', display: 'flex', alignItems: 'center' }}>
          <Link to="/" style={{ display: 'flex', alignItems: 'center', textDecoration: 'none' }}>
            <MenuOutlined style={{ fontSize: '40px', color: '#245B7B' }} />
            <span style={{ marginLeft: '10px', fontSize: '32px', color: '#245B7B' }}>Главная</span>
          </Link>
        </div>
      )}

      {!isAuthPage && !isProfilePage && !isTablePage && !isEditPage && !isAddPage && (
        <div className="centered-container">
          <div className="button-container">
            {isAuthenticated ? (
              <>
                <Link to="/profile/">
                  <Button type="default" className="button_style_1">
                    Личный кабинет
                  </Button>
                </Link>
                <Button
                  type="primary" className="button_style_2"
                  onClick={handleLogout}>
                  Выйти
                </Button>
              </>
            ) : (
              <>
                <Link to="/login/">
                  <Button type="primary" className="button_style_2">
                    Войти
                  </Button>
                </Link>
                <Link to="/register/">
                  <Button type="default" className="button_style_1">
                    Регистрация
                  </Button>
                </Link>
              </>
            )}
          </div>

          <Divider style={{ fontSize: '32px', borderColor: '#245B7B' }}>
            Список таблиц
          </Divider>

          <Menu mode="inline" className="menu">
            {DB_tables.map((table) => (
              <Menu.Item className="menu-item" key={table.path} >
                <Link to={table.path}>{table.name}</Link>
              </Menu.Item>
            ))}
          </Menu>

        </div>
      )}

      <Routes>
        <Route path="/login/" element={<Login setIsAuthenticated={setIsAuthenticated} />} />
        <Route path="/register/" element={<Register setIsAuthenticated={setIsAuthenticated} />} />
        <Route path="/profile/" element={<Profile setIsAuthenticated={setIsAuthenticated} />} />

        <Route path="/basic_scholarship/" element={<DB_table tableName="basic_scholarship" tableTitle="Базовые стипендии" isAuthenticated={isAuthenticated} />} />
        <Route path="/university_coefficient/" element={<DB_table tableName="university_coefficient" tableTitle="Коэффициенты по ВУЗам" isAuthenticated={isAuthenticated} />} />
        <Route path="/university_group/" element={<DB_table tableName="university_group" tableTitle="Университетские группы" isAuthenticated={isAuthenticated} />} />
        <Route path="/student/" element={<DB_table tableName="student" tableTitle="Студенты" isAuthenticated={isAuthenticated} />} />
        <Route path="/scholarship_history/" element={<DB_table tableName="scholarship_history" tableTitle="История назначения стипендий" isAuthenticated={isAuthenticated} />} />

        <Route path="/update/:tableName/:id" element={<EditRecord/>} />
        <Route path="/create/:tableName/" element={<AddRecord/>} />
      </Routes>

      <Modal
        title="Добавить новую запись"
        visible={isModalVisible}
        onCancel={handleCancel}
        footer={null}
      >
        <AddRecord onClose={handleCancel} />
      </Modal>

    </>
  );
};

const AppWrapper = () => (
  <Router>
    <App />
  </Router>
);

export default AppWrapper;








