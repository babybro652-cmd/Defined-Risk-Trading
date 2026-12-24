// Minimal ExcelScript typings (subset used by StampAndNotify_v6 / ImportFromV5 / UpgradeToV6), signatures as in the Office Scripts docs.
declare namespace ExcelScript {
  enum InsertShiftDirection { down = "Down", right = "Right" }
  enum RangeCopyType { all = "All", formulas = "Formulas", values = "Values", formats = "Formats" }
  enum ClearApplyTo { all = "All", formats = "Formats", contents = "Contents" }
  enum ConditionalFormatType { custom = "Custom", dataBar = "DataBar", colorScale = "ColorScale" }
  enum HorizontalAlignment { general = "General", left = "Left", center = "Center" }
  enum VerticalAlignment { top = "Top", center = "Center", bottom = "Bottom" }
  enum DataValidationAlertStyle { stop = "Stop", warning = "Warning", information = "Information" }
  interface Workbook {
    getTable(name: string): Table | undefined;
    getWorksheet(name: string): Worksheet | undefined;
    addWorksheet(name?: string): Worksheet;
    getNamedItem(name: string): NamedItem | undefined;
    addNamedItem(name: string, reference: Range | string, comment?: string): NamedItem;
    addTable(address: Range | string, hasHeaders: boolean): Table;
  }
  interface NamedItem { getName(): string; }
  interface Worksheet {
    getName(): string;
    getRange(address?: string): Range;
    getRangeByIndexes(startRow: number, startColumn: number, rowCount: number, columnCount: number): Range;
    getUsedRange(valuesOnly?: boolean): Range;
    getPosition(): number;
    setPosition(position: number): void;
    setTabColor(tabColor: string): void;
    getFreezePanes(): WorksheetFreezePanes;
  }
  interface WorksheetFreezePanes { freezeAt(frozenRange: Range | string): void; }
  interface Table {
    getName(): string;
    setName(name: string): void;
    getWorksheet(): Worksheet;
    getRange(): Range;
    getHeaderRowRange(): Range;
    getRangeBetweenHeaderAndTotal(): Range;
    addColumn(index?: number, values?: (boolean | string | number)[], name?: string): TableColumn;
    addRow(index?: number, values?: (boolean | string | number)[]): void;
    setPredefinedTableStyle(predefinedTableStyle: string): void;
  }
  interface TableColumn { getName(): string; }
  interface Range {
    getValues(): (string | number | boolean)[][];
    getFormulas(): string[][];
    setValues(values: (string | number | boolean)[][]): void;
    setValue(value: string | number | boolean): void;
    setFormulas(formulas: string[][]): void;
    setFormula(formula: string): void;
    setNumberFormat(numberFormat: string): void;
    getFormat(): RangeFormat;
    getCell(row: number, column: number): Range;
    getColumn(column: number): Range;
    getResizedRange(deltaRows: number, deltaColumns: number): Range;
    getEntireColumn(): Range;
    getRowIndex(): number;
    getColumnIndex(): number;
    getRowCount(): number;
    getColumnCount(): number;
    getWorksheet(): Worksheet;
    getAddress(): string;
    insert(shift: InsertShiftDirection): Range;
    clear(applyTo?: ClearApplyTo): void;
    merge(across?: boolean): void;
    unmerge(): void;
    copyFrom(sourceRange: Range | string, copyType?: RangeCopyType, skipBlanks?: boolean, transpose?: boolean): void;
    setColumnHidden(columnHidden: boolean): void;
    getDataValidation(): DataValidation;
    addConditionalFormat(type: ConditionalFormatType): ConditionalFormat;
    getConditionalFormats(): ConditionalFormat[];
  }
  interface RangeFormat {
    getFill(): RangeFill;
    getFont(): RangeFont;
    setWrapText(wrapText: boolean): void;
    setHorizontalAlignment(a: HorizontalAlignment): void;
    setVerticalAlignment(a: VerticalAlignment): void;
    setColumnWidth(columnWidth: number): void;
    setRowHeight(rowHeight: number): void;
  }
  interface RangeFill { setColor(color: string): void; }
  interface RangeFont {
    setColor(color: string): void; setBold(bold: boolean): void; setItalic(italic: boolean): void; setSize(size: number): void;
  }
  interface DataValidation {
    clear(): void;
    setRule(rule: DataValidationRule): void;
    setErrorAlert(errorAlert: DataValidationErrorAlert): void;
  }
  interface DataValidationRule { list?: ListDataValidation; }
  interface ListDataValidation { inCellDropDown: boolean; source: string | Range; }
  interface DataValidationErrorAlert { message: string; showAlert: boolean; style: DataValidationAlertStyle; title: string; }
  interface ConditionalFormat {
    getType(): ConditionalFormatType;
    getCustom(): CustomConditionalFormat;
    getPriority(): number;
    setPriority(priority: number): void;
  }
  interface CustomConditionalFormat { getRule(): ConditionalFormatRule; getFormat(): ConditionalRangeFormat; }
  interface ConditionalFormatRule { getFormula(): string; setFormula(formula: string): void; }
  interface ConditionalRangeFormat { getFill(): ConditionalRangeFill; getFont(): ConditionalRangeFont; }
  interface ConditionalRangeFill { setColor(color: string): void; }
  interface ConditionalRangeFont { setColor(color: string): void; setBold(bold: boolean): void; }
}
