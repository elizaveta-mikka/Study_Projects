const tableFormation = (columns, sortField, sortOrder, setSortField, setSortOrder) => {
    return columns.map(col => {

        return {
            ...col,
            sorter: col.sorter !== false,
            sortOrder: sortField === col.dataIndex ? sortOrder : undefined,
            className: sortField === col.dataIndex ? 'no-sort-highlight' : '',
            onHeaderCell: (column) => ({
                onClick: () => {
                    if (column.sorter !== false) {
                        const newSortOrder = sortOrder === 'asc' ? 'desc' : 'asc';
                        setSortField(column.dataIndex);
                        setSortOrder(newSortOrder);
                    }
                },
            }),
        };
    });
};

export default tableFormation;

